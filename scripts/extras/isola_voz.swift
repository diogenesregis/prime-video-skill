// Isola a voz com o AUSoundIsolation da Apple (o mesmo "Isolamento de voz" do Final Cut), offline e gratis.
// uso: isola_voz entrada.wav saida.wav [mistura 0-100]      (lista os parametros do AU na primeira linha)
import AVFoundation

func fourCC(_ s: String) -> FourCharCode { var r: FourCharCode = 0; for c in s.utf8 { r = (r << 8) + FourCharCode(c) }; return r }

let a = CommandLine.arguments
guard a.count >= 3 else { print("uso: isola_voz entrada.wav saida.wav [mistura]"); exit(1) }
let mistura: Float = a.count > 3 ? (Float(a[3]) ?? 100) : 100
do {
    let arq = try AVAudioFile(forReading: URL(fileURLWithPath: a[1]))
    let fmt = arq.processingFormat
    let motor = AVAudioEngine()
    let toca = AVAudioPlayerNode()
    let desc = AudioComponentDescription(componentType: kAudioUnitType_Effect, componentSubType: fourCC("vois"),
                                         componentManufacturer: fourCC("appl"), componentFlags: 0, componentFlagsMask: 0)
    let iso = AVAudioUnitEffect(audioComponentDescription: desc)
    motor.attach(toca); motor.attach(iso)
    motor.connect(toca, to: iso, format: fmt)
    motor.connect(iso, to: motor.mainMixerNode, format: fmt)
    try motor.enableManualRenderingMode(.offline, format: fmt, maximumFrameCount: 4096)
    if let arvore = iso.auAudioUnit.parameterTree {
        for p in arvore.allParameters {
            print("param", p.address, p.identifier, p.displayName, p.minValue, p.maxValue, p.value)
            if p.displayName.lowercased().contains("mix") || p.identifier.lowercased().contains("mix") { p.value = mistura }
        }
    }
    print("latencia AU (s):", iso.auAudioUnit.latency)
    try motor.start()
    toca.scheduleFile(arq, at: nil)
    toca.play()
    let saida = try AVAudioFile(forWriting: URL(fileURLWithPath: a[2]), settings: fmt.settings,
                                commonFormat: .pcmFormatFloat32, interleaved: false)
    let buf = AVAudioPCMBuffer(pcmFormat: motor.manualRenderingFormat, frameCapacity: motor.manualRenderingMaximumFrameCount)!
    let total = arq.length + AVAudioFramePosition(fmt.sampleRate * 2)   // 2 s de cauda pra latencia
    while motor.manualRenderingSampleTime < total {
        let n = min(AVAudioFrameCount(total - motor.manualRenderingSampleTime), buf.frameCapacity)
        let st = try motor.renderOffline(n, to: buf)
        switch st {
        case .success: try saida.write(from: buf)
        case .insufficientDataFromInputNode, .cannotDoInCurrentContext: continue
        case .error: print("erro de render"); exit(2)
        @unknown default: break
        }
    }
    motor.stop()
    print("ok", a[2])
} catch { print("erro:", error); exit(3) }
