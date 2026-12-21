Write-Output "Starting diagnostic"

Add-Type -AssemblyName System.Speech
$ci = New-Object System.Globalization.CultureInfo('en-US')
$rec = New-Object System.Speech.Recognition.SpeechRecognitionEngine($ci)
$done = New-Object System.Threading.ManualResetEventSlim($false)
$state = @{ text = ''; error = '' }
$msgData = @{ state = $state; done = $done }

$subRec = Register-ObjectEvent -InputObject $rec -EventName SpeechRecognized -MessageData $msgData -Action {
    if ($EventArgs.Result -ne $null) {
        $Event.MessageData.state.text = $EventArgs.Result.Text
    }
    $Event.MessageData.done.Set()
}

$subDone = Register-ObjectEvent -InputObject $rec -EventName RecognizeCompleted -MessageData $msgData -Action {
    if ($EventArgs.Error -ne $null) {
        $Event.MessageData.state.error = $EventArgs.Error.Message
    }
    $Event.MessageData.done.Set()
}

try {
    $rec.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
    Write-Output "Recognizer initialized"

    $rec.SetInputToDefaultAudioDevice()
    Write-Output "Microphone connected"

    Write-Output "Listening now — speak a sentence"
    $rec.RecognizeAsync([System.Speech.Recognition.RecognizeMode]::Single)

    if (-not $done.Wait(10000)) {
        $rec.RecognizeAsyncCancel()
    }

    Write-Output "Recognition completed"
    if ($state.error) {
        Write-Output "Recognition error: $($state.error)"
    }
    Write-Output "Recognized text: '$($state.text)'"
}
catch {
    Write-Output "Diagnostic error: $($_.Exception.Message)"
}
finally {
    Unregister-Event -SourceIdentifier $subRec.Name -ErrorAction SilentlyContinue
    Unregister-Event -SourceIdentifier $subDone.Name -ErrorAction SilentlyContinue
    $done.Dispose()
    $rec.Dispose()
}
