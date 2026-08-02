/**
 * Records microphone audio using AudioContext and outputs a WAV blob.
 * No FFmpeg required — raw PCM is encoded directly in JavaScript.
 * Sample rate: 16000 Hz mono (matches Whisper's expected format).
 */

const SAMPLE_RATE = 16000

function encodeWav(float32Array, sampleRate) {
  const length = float32Array.length
  const buffer = new ArrayBuffer(44 + length * 2)
  const view = new DataView(buffer)

  const writeString = (offset, str) => {
    for (let i = 0; i < str.length; i++) {
      view.setUint8(offset + i, str.charCodeAt(i))
    }
  }

  // WAV header
  writeString(0, 'RIFF')
  view.setUint32(4, 36 + length * 2, true)        // file size - 8
  writeString(8, 'WAVE')
  writeString(12, 'fmt ')
  view.setUint32(16, 16, true)                     // PCM chunk size
  view.setUint16(20, 1, true)                      // PCM format
  view.setUint16(22, 1, true)                      // mono
  view.setUint32(24, sampleRate, true)             // sample rate
  view.setUint32(28, sampleRate * 2, true)         // byte rate
  view.setUint16(32, 2, true)                      // block align
  view.setUint16(34, 16, true)                     // bits per sample
  writeString(36, 'data')
  view.setUint32(40, length * 2, true)             // data chunk size

  // PCM samples: float32 → int16
  let offset = 44
  for (let i = 0; i < length; i++) {
    const s = Math.max(-1, Math.min(1, float32Array[i]))
    view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7FFF, true)
    offset += 2
  }

  return new Blob([buffer], { type: 'audio/wav' })
}

export function useAudioRecorder() {
  let audioContext = null
  let sourceNode = null
  let processorNode = null
  let stream = null
  let samples = []
  let recording = false

  const start = async () => {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { sampleRate: SAMPLE_RATE, channelCount: 1, echoCancellation: true }
    })

    audioContext = new AudioContext({ sampleRate: SAMPLE_RATE })
    sourceNode = audioContext.createMediaStreamSource(stream)

    // ScriptProcessorNode: capture raw PCM chunks
    processorNode = audioContext.createScriptProcessor(4096, 1, 1)
    samples = []
    recording = true

    processorNode.onaudioprocess = (e) => {
      if (!recording) return
      const chunk = e.inputBuffer.getChannelData(0)
      samples.push(new Float32Array(chunk))
    }

    sourceNode.connect(processorNode)
    processorNode.connect(audioContext.destination)
  }

  const stop = () => {
    recording = false

    if (processorNode) {
      processorNode.disconnect()
      processorNode = null
    }
    if (sourceNode) {
      sourceNode.disconnect()
      sourceNode = null
    }
    if (stream) {
      stream.getTracks().forEach(t => t.stop())
      stream = null
    }

    // Flatten all chunks
    const totalLength = samples.reduce((s, a) => s + a.length, 0)
    const merged = new Float32Array(totalLength)
    let offset = 0
    for (const chunk of samples) {
      merged.set(chunk, offset)
      offset += chunk.length
    }
    samples = []

    const actualRate = audioContext ? audioContext.sampleRate : SAMPLE_RATE

    if (audioContext) {
      audioContext.close()
      audioContext = null
    }

    return encodeWav(merged, actualRate)
  }

  return { start, stop }
}
