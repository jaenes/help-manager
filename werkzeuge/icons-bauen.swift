// Erzeugt die App-Symbole des HeLP Managers aus dem Manager-Symbol (Baum mit Buch und drei Personen) auf Weiß.
// Aufruf: swift werkzeuge/icons-bauen.swift werkzeuge/manager-symbol.png werkzeuge/icons
//         swift werkzeuge/icons-bauen.swift werkzeuge/manager-symbol.png werkzeuge/icons-beta beta
import AppKit

let args = CommandLine.arguments
let quelle = NSImage(contentsOfFile: args[1])!
let ziel = args[2]
let beta = args.count > 3 && args[3] == "beta"
let pink = NSColor(srgbRed: 254/255, green: 1/255, blue: 118/255, alpha: 1)

func symbol(_ groesse: CGFloat, rand: CGFloat, rund: Bool, datei: String) {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(groesse), pixelsHigh: Int(groesse), bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    NSGraphicsContext.current?.imageInterpolation = .high
    let flaeche = NSRect(x: 0, y: 0, width: groesse, height: groesse)
    let form = rund ? NSBezierPath(roundedRect: flaeche.insetBy(dx: groesse * 0.06, dy: groesse * 0.06), xRadius: groesse * 0.2, yRadius: groesse * 0.2) : NSBezierPath(rect: flaeche)
    NSColor.white.set(); form.fill()
    NSGraphicsContext.current!.cgContext.saveGState(); form.addClip()
    let innen = groesse * (1 - 2 * rand)
    let q = quelle.size
    let s = min(innen / q.width, innen / q.height)
    let w = q.width * s, h = q.height * s
    quelle.draw(in: NSRect(x: (groesse - w) / 2, y: (groesse - h) / 2, width: w, height: h))
    NSGraphicsContext.current!.cgContext.restoreGState()
    if beta {
        // Rosa Band „BETA“ quer über die untere Ecke (wie bei HeLP Desk Beta)
        let ctx = NSGraphicsContext.current!.cgContext
        ctx.saveGState()
        form.addClip()
        ctx.translateBy(x: groesse * 0.74, y: groesse * 0.26)
        ctx.rotate(by: .pi / 4)
        let bh = groesse * 0.16
        pink.set()
        NSRect(x: -groesse, y: -bh / 2, width: groesse * 2, height: bh).fill()
        let schrift = NSFont.systemFont(ofSize: bh * 0.62, weight: .heavy)
        let txt = NSAttributedString(string: "BETA", attributes: [.font: schrift, .foregroundColor: NSColor.white, .kern: bh * 0.06])
        let ts = txt.size()
        txt.draw(at: NSPoint(x: -ts.width / 2, y: -ts.height / 2))
        ctx.restoreGState()
    }
    NSGraphicsContext.restoreGraphicsState()
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "\(ziel)/\(datei)"))
    print("→", datei)
}

symbol(192, rand: 0.07, rund: true, datei: "icon-192.png")
symbol(512, rand: 0.07, rund: true, datei: "icon-512.png")
symbol(512, rand: 0.1, rund: false, datei: "maskable-512.png")
symbol(180, rand: 0.05, rund: false, datei: "apple-touch-icon.png")
symbol(64, rand: 0.05, rund: true, datei: "favicon-64.png")
