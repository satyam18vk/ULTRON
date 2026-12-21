"""Windows-native microphone, speech recognition and speech synthesis."""

from __future__ import annotations

import base64
import subprocess
from typing import Any, Dict, List


def _run_powershell(
    script: str, timeout: int = 20
) -> subprocess.CompletedProcess[str]:
    encoded = base64.b64encode(
        script.encode("utf-16-le")
    ).decode("ascii")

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
    script = (
        "Get-CimInstance Win32_SoundDevice "
        "-ErrorAction SilentlyContinue | "
        "Where-Object { $_.Status -eq 'OK' } | "
        "ForEach-Object { $_.Name }"
    )

    proc = _run_powershell(script, timeout=10)

    if proc.returncode != 0:
        return []

    return [
        line.strip()
        for line in proc.stdout.splitlines()
        if line.strip()
    ]


def list_installed_recognizers() -> List[str]:
    script = (
        "Add-Type -AssemblyName System.Speech; "
        "[System.Speech.Recognition.SpeechRecognitionEngine]"
        "::InstalledRecognizers() | "
        "ForEach-Object { $_.Culture.Name }"
    )

    proc = _run_powershell(script, timeout=10)

    if proc.returncode != 0:
        return []

    return [
        line.strip()
        for line in proc.stdout.splitlines()
        if line.strip()
    ]


def list_installed_voices() -> List[Dict[str, str]]:
    script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "try { "
        "$s.GetInstalledVoices() | "
        "Where-Object { $_.Enabled } | "
        "ForEach-Object { "
        '"$($_.VoiceInfo.Culture.Name)|$($_.VoiceInfo.Name)" '
        "} "
        "} finally { $s.Dispose() }"
    )

    proc = _run_powershell(script, timeout=10)

    if proc.returncode != 0:
        return []

    voices: List[Dict[str, str]] = []

    for line in proc.stdout.splitlines():
        if "|" in line:
            culture, name = line.strip().split("|", 1)

            voices.append({
                "culture": culture.strip(),
                "name": name.strip(),
            })

    return voices


class WindowsMicrophoneBackend:

    def __init__(self, timeout_seconds: int = 10) -> None:
        self.timeout_seconds = max(1, int(timeout_seconds))

    def detect_devices(self) -> List[str]:
        return detect_microphones()

    def listen(self) -> Dict[str, Any]:
        devices = self.detect_devices()

        if not devices:
            raise RuntimeError(
                "No active Windows audio/microphone device detected."
            )

        return {
            "source": "windows_default_mic",
            "timeout_seconds": self.timeout_seconds,
        }


class WindowsSpeechToTextBackend:

    def __init__(self, timeout_seconds: int = 10) -> None:
        self.timeout_seconds = max(1, int(timeout_seconds))

    def transcribe(
        self,
        audio: Any = None,
        language: str = "en",
    ) -> str:

        lang_prefix = (
            (language or "en").strip().lower().split("-")[0]
        )

        recognizers = list_installed_recognizers()

        matching = [
            culture
            for culture in recognizers
            if culture.lower().startswith(lang_prefix)
        ]

        if not matching:
            raise RuntimeError(
                f"No Windows speech recognizer installed for "
                f"language '{language}'. Available: "
                f"{recognizers or 'none'}."
            )

        timeout = (
            max(1, int(audio.get(
                "timeout_seconds",
                self.timeout_seconds,
            )))
            if isinstance(audio, dict)
            else self.timeout_seconds
        )

        culture = matching[0]

        # Primary engine: Windows Runtime speech recognition.
        winrt_script = (
            "$ErrorActionPreference = 'Stop'; "
            "Add-Type -AssemblyName System.Runtime.WindowsRuntime; "

            "$null = [Windows.Media.SpeechRecognition.SpeechRecognizer, "
            "Windows.Media.SpeechRecognition, ContentType=WindowsRuntime]; "

            "$null = [Windows.Globalization.Language, "
            "Windows.Globalization, ContentType=WindowsRuntime]; "

            "$asTaskGeneric = "
            "([System.WindowsRuntimeSystemExtensions]::GetMethods() | "
            "Where-Object { $_.Name -eq 'AsTask' -and "
            "$_.GetParameters().Count -eq 1 -and "
            "$_.GetParameters()[0].ParameterType.Name "
            "-eq 'IAsyncOperation`1' })[0]; "

            "if ($null -eq $asTaskGeneric) { "
            "throw 'WinRT AsTask method unavailable.' "
            "}; "

            "function Await-WinRT($operation, $resultType, $waitMs) { "
            "$method = $asTaskGeneric.MakeGenericMethod($resultType); "
            "$task = $method.Invoke($null, @($operation)); "
            "if (-not $task.Wait($waitMs)) { "
            "throw 'WinRT operation timed out.' "
            "}; "
            "return $task.Result "
            "}; "

            f"$lang = New-Object Windows.Globalization.Language('{culture}'); "
            "$rec = New-Object Windows.Media.SpeechRecognition.SpeechRecognizer($lang); "

            "try { "
            "$compiled = Await-WinRT "
            "($rec.CompileConstraintsAsync()) "
            "([Windows.Media.SpeechRecognition.SpeechRecognitionCompilationResult]) "
            f"({timeout * 1000}); "

            "if ($null -eq $compiled -or "
            "$compiled.Status -ne 'Success') { "
            "throw 'WinRT constraints failed.' "
            "}; "

            "$result = Await-WinRT "
            "($rec.RecognizeAsync()) "
            "([Windows.Media.SpeechRecognition.SpeechRecognitionResult]) "
            f"({timeout * 1000}); "

            "if ($null -ne $result -and "
            "-not [string]::IsNullOrWhiteSpace($result.Text)) { "
            "[Console]::Out.WriteLine($result.Text) "
            "} "
            "} finally { $rec.Dispose() }"
        )

        print("Listening...", flush=True)

        try:
            proc = _run_powershell(
                winrt_script,
                timeout=timeout + 10,
            )

            if proc.returncode == 0:
                recognized = proc.stdout.strip()

                if recognized:
                    return recognized

                print(
                    "WinRT returned empty text. Trying SAPI...",
                    flush=True,
                )
            else:
                print(
                    "WinRT failed. Trying SAPI...",
                    flush=True,
                )

        except subprocess.TimeoutExpired:
            print(
                "WinRT timed out. Trying SAPI...",
                flush=True,
            )

        # Fallback engine: Windows SAPI asynchronous recognition.
        script = (
            "$ErrorActionPreference = 'Stop'; "
            "Add-Type -AssemblyName System.Speech; "

            f"$ci = New-Object System.Globalization.CultureInfo('{culture}'); "

            "# SpeechRecognizer fallback using System.Speech; "
            "$rec = New-Object "
            "System.Speech.Recognition.SpeechRecognitionEngine($ci); "

            "$done = New-Object System.Threading.ManualResetEventSlim($false); "
            "$state = @{ text = '' }; "
            "$msgData = @{ state = $state; done = $done }; "

            "$subRec = Register-ObjectEvent -InputObject $rec "
            "-EventName SpeechRecognized -MessageData $msgData -Action { "
            "if ($EventArgs.Result -ne $null) { "
            "$Event.MessageData.state.text = $EventArgs.Result.Text "
            "}; "
            "$Event.MessageData.done.Set() "
            "}; "

            "$subDone = Register-ObjectEvent -InputObject $rec "
            "-EventName RecognizeCompleted -MessageData $msgData -Action { "
            "$Event.MessageData.done.Set() "
            "}; "

            "try { "
            "$rec.LoadGrammar((New-Object "
            "System.Speech.Recognition.DictationGrammar)); "

            "$rec.SetInputToDefaultAudioDevice(); "

            "$rec.RecognizeAsync("
            "[System.Speech.Recognition.RecognizeMode]::Single); "

            f"if (-not $done.Wait({timeout * 1000})) {{ "
            "$rec.RecognizeAsyncCancel() "
            "}; "

            "if ($state.text) { "
            "[Console]::Out.WriteLine($state.text) "
            "} "
            "} finally { "
            "Unregister-Event -SourceIdentifier $subRec.Name "
            "-ErrorAction SilentlyContinue; "

            "Unregister-Event -SourceIdentifier $subDone.Name "
            "-ErrorAction SilentlyContinue; "

            "$done.Dispose(); "
            "$rec.Dispose() "
            "}"
        )

        try:
            proc = _run_powershell(
                script,
                timeout=timeout + 10,
            )

        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                "Speech recognition timed out."
            ) from exc

        if proc.returncode != 0:
            err = (proc.stderr or "").strip()

            raise RuntimeError(
                err or "Windows SAPI speech recognition failed."
            )

        return proc.stdout.strip()


class WindowsTextToSpeechBackend:

    def synthesize(
        self,
        text: str,
        language: str = "en",
    ) -> bool:

        spoken = str(text or "").strip()

        if not spoken:
            return False

        lang_prefix = (
            (language or "en").strip().lower().split("-")[0]
        )

        voices = list_installed_voices()

        matching = [
            voice
            for voice in voices
            if voice["culture"].lower().startswith(lang_prefix)
        ]

        if not matching:
            available = [
                voice["culture"] for voice in voices
            ]

            raise RuntimeError(
                f"No Windows TTS voice installed for "
                f"language '{language}'. Available: "
                f"{available or 'none'}."
            )

        voice_name = matching[0]["name"].replace("'", "''")

        encoded_text = base64.b64encode(
            spoken.encode("utf-8")
        ).decode("ascii")

        script = (
            "$ErrorActionPreference = 'Stop'; "
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "try { "
            f"$s.SelectVoice('{voice_name}'); "
            "$txt = [System.Text.Encoding]::UTF8.GetString("
            "[System.Convert]::FromBase64String("
            f"'{encoded_text}')); "
            "$s.Speak($txt) "
            "} finally { $s.Dispose() }"
        )

        try:
            proc = _run_powershell(
                script,
                timeout=30,
            )

        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                "Text-to-speech timed out."
            ) from exc

        if proc.returncode != 0:
            err = (proc.stderr or "").strip()

            raise RuntimeError(
                err or "Text-to-speech synthesis failed."
            )

        return True