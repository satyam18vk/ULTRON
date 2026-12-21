"""Windows-native SAPI (System.Speech) backends for microphone, STT, and TTS."""

from __future__ import annotations

import base64
import subprocess
from typing import Any, Dict, List, Optional


def _run_powershell(script: str, timeout: int = 20) -> subprocess.CompletedProcess[str]:
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    return subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-EncodedCommand",
            encoded,
        ],
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def detect_microphones() -> List[str]:
    """Return a list of detected Windows audio input/sound devices."""
    script = (
        "Get-CimInstance Win32_SoundDevice -ErrorAction SilentlyContinue | "
        "Where-Object { $_.Status -eq 'OK' } | "
        "ForEach-Object { $_.Name }"
    )
    proc = _run_powershell(script, timeout=10)
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def list_installed_recognizers() -> List[str]:
    """Return installed System.Speech recognition cultures (e.g. 'en-US')."""
    script = (
        "Add-Type -AssemblyName System.Speech; "
        "[System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | "
        "ForEach-Object { $_.Culture.Name }"
    )
    proc = _run_powershell(script, timeout=10)
    if proc.returncode != 0:
        return []
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def list_installed_voices() -> List[Dict[str, str]]:
    """Return installed System.Speech synthesizer voices with name and culture."""
    script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.GetInstalledVoices() | Where-Object { $_.Enabled } | "
        "ForEach-Object { \"$($_.VoiceInfo.Culture.Name)|$($_.VoiceInfo.Name)\" }; "
        "$s.Dispose()"
    )
    proc = _run_powershell(script, timeout=10)
    if proc.returncode != 0:
        return []
    voices: List[Dict[str, str]] = []
    for line in proc.stdout.splitlines():
        if "|" in line:
            culture, name = line.strip().split("|", 1)
            voices.append({"culture": culture.strip(), "name": name.strip()})
    return voices


class WindowsMicrophoneBackend:
    """Windows microphone availability and live capture marker."""

    def __init__(self, timeout_seconds: int = 10) -> None:
        self.timeout_seconds = max(1, int(timeout_seconds))

    def detect_devices(self) -> List[str]:
        return detect_microphones()

    def listen(self) -> Dict[str, Any]:
        devices = self.detect_devices()
        if not devices:
            raise RuntimeError("No active Windows audio/microphone device detected.")
        return {"source": "windows_default_mic", "timeout_seconds": self.timeout_seconds}


class WindowsSpeechToTextBackend:
    """Windows System.Speech.Recognition backend (no recordings saved to disk)."""

    def __init__(self, timeout_seconds: int = 10) -> None:
        self.timeout_seconds = max(1, int(timeout_seconds))

    def transcribe(self, audio: Any = None, language: str = "en") -> str:
        lang_prefix = (language or "en").strip().lower().split("-")[0]
        recognizers = list_installed_recognizers()
        matching = [r for r in recognizers if r.lower().startswith(lang_prefix)]
        if not matching:
            raise RuntimeError(
                f"No Windows speech recognizer installed for language '{language}'. "
                f"Available: {recognizers or 'none'}."
            )

        timeout = (
            int(audio.get("timeout_seconds", self.timeout_seconds))
            if isinstance(audio, dict)
            else self.timeout_seconds
        )
        culture = matching[0]
        winrt_script = (
            "Add-Type -AssemblyName System.Runtime.WindowsRuntime; "
            "$null = [Windows.Media.SpeechRecognition.SpeechRecognizer, Windows.Media.SpeechRecognition, ContentType=WindowsRuntime]; "
            "$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]; "
            "function Await($WinRtTask, $ResultType) { "
            "  $asTask = $asTaskGeneric.MakeGenericMethod($ResultType); "
            "  $netTask = $asTask.Invoke($null, @($WinRtTask)); "
            f"  if (-not $netTask.Wait({timeout * 1000})) {{ return $null }} "
            "  return $netTask.Result "
            "} "
            "$rec = New-Object Windows.Media.SpeechRecognition.SpeechRecognizer; "
            "try { "
            "  $comp = Await ($rec.CompileConstraintsAsync()) ([Windows.Media.SpeechRecognition.SpeechRecognitionCompilationResult]); "
            "  if ($comp -eq $null -or $comp.Status -ne 'Success') { throw 'WinRT constraint compilation failed.' } "
            "  $res = Await ($rec.RecognizeAsync()) ([Windows.Media.SpeechRecognition.SpeechRecognitionResult]); "
            "  if ($res -ne $null -and $res.Text) { Write-Output $res.Text } "
            "} finally { $rec.Dispose() }"
        )
        print("Listening...", flush=True)
        try:
            proc = _run_powershell(winrt_script, timeout=timeout + 10)
            if proc.returncode == 0:
                return proc.stdout.strip()
        except subprocess.TimeoutExpired:
            pass

        # Fallback to System.Speech if WinRT is unavailable
        script = (
            "Add-Type -AssemblyName System.Speech; "
            f"$ci = New-Object System.Globalization.CultureInfo('{culture}'); "
            "$rec = New-Object System.Speech.Recognition.SpeechRecognitionEngine($ci); "
            "$done = New-Object System.Threading.ManualResetEventSlim($false); "
            "$state = @{ text = '' }; "
            "$msgData = @{ state = $state; done = $done }; "
            "$subRec = Register-ObjectEvent -InputObject $rec -EventName SpeechRecognized -MessageData $msgData -Action { "
            "  if ($EventArgs.Result -ne $null) { $Event.MessageData.state.text = $EventArgs.Result.Text } "
            "  $Event.MessageData.done.Set() "
            "}; "
            "$subDone = Register-ObjectEvent -InputObject $rec -EventName RecognizeCompleted -MessageData $msgData -Action { "
            "  $Event.MessageData.done.Set() "
            "}; "
            "try { "
            "  $rec.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar)); "
            "  $rec.SetInputToDefaultAudioDevice(); "
            "  $rec.RecognizeAsync([System.Speech.Recognition.RecognizeMode]::Single); "
            f"  if (-not $done.Wait({timeout * 1000})) {{ $rec.RecognizeAsyncCancel() }} "
            "  if ($state.text) { Write-Output $state.text } "
            "} finally { "
            "  Unregister-Event -SourceIdentifier $subRec.Name -ErrorAction SilentlyContinue; "
            "  Unregister-Event -SourceIdentifier $subDone.Name -ErrorAction SilentlyContinue; "
            "  $done.Dispose(); "
            "  $rec.Dispose() "
            "}"
        )
        try:
            proc = _run_powershell(script, timeout=timeout + 10)
        except subprocess.TimeoutExpired as exc:
            err = (exc.stderr or "").strip() if hasattr(exc, "stderr") else ""
            raise RuntimeError(err or "Speech recognition timed out.") from exc
        if proc.returncode != 0:
            err = (proc.stderr or "").strip() or "Speech recognition failed."
            raise RuntimeError(err)
        return proc.stdout.strip()


class WindowsTextToSpeechBackend:
    """Windows System.Speech.Synthesis backend for English and Hindi."""

    def synthesize(self, text: str, language: str = "en") -> bool:
        spoken = str(text or "").strip()
        if not spoken:
            return False

        lang_prefix = (language or "en").strip().lower().split("-")[0]
        voices = list_installed_voices()
        matching = [v for v in voices if v["culture"].lower().startswith(lang_prefix)]
        if not matching:
            raise RuntimeError(
                f"No Windows TTS voice installed for language '{language}'. "
                f"Available cultures: {[v['culture'] for v in voices] or 'none'}."
            )

        voice_name = matching[0]["name"].replace("'", "''")
        b64_text = base64.b64encode(spoken.encode("utf-8")).decode("ascii")
        winrt_script = (
            "Add-Type -AssemblyName System.Runtime.WindowsRuntime; "
            "$null = [Windows.Media.SpeechRecognition.SpeechRecognizer, Windows.Media.SpeechRecognition, ContentType=WindowsRuntime]; "
            "$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]; "
            "function Await($WinRtTask, $ResultType) { "
            "  $asTask = $asTaskGeneric.MakeGenericMethod($ResultType); "
            "  $netTask = $asTask.Invoke($null, @($WinRtTask)); "
            f"  if (-not $netTask.Wait({timeout * 1000})) {{ return $null }} "
            "  return $netTask.Result "
            "} "
            "$rec = New-Object Windows.Media.SpeechRecognition.SpeechRecognizer; "
            "try { "
            "  $comp = Await ($rec.CompileConstraintsAsync()) ([Windows.Media.SpeechRecognition.SpeechRecognitionCompilationResult]); "
            "  if ($comp -eq $null -or $comp.Status -ne 'Success') { throw 'WinRT constraint compilation failed.' } "
            "  $res = Await ($rec.RecognizeAsync()) ([Windows.Media.SpeechRecognition.SpeechRecognitionResult]); "
            "  if ($res -ne $null -and $res.Text) { Write-Output $res.Text } "
            "} finally { $rec.Dispose() }"
        )
        print("Listening...", flush=True)
        try:
            proc = _run_powershell(winrt_script, timeout=timeout + 10)
            if proc.returncode == 0:
                return proc.stdout.strip()
        except subprocess.TimeoutExpired:
            pass

        # Fallback to System.Speech if WinRT is unavailable
        script = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$s.SelectVoice('{voice_name}'); "
            f"$txt = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String('{b64_text}')); "
            "$s.Speak($txt); "
            "$s.Dispose()"
        )
        proc = _run_powershell(script, timeout=30)
        if proc.returncode != 0:
            err = (proc.stderr or "").strip() or "Text-to-speech synthesis failed."
            raise RuntimeError(err)
        return True
