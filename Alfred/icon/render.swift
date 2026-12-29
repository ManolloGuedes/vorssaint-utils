// SPDX-License-Identifier: GPL-3.0-or-later

// Renders the SVG masters beside this file to the PNGs the build reads.
// Run after editing an SVG: swift Alfred/icon/render.swift
import AppKit

let folder = URL(fileURLWithPath: CommandLine.arguments[0]).deletingLastPathComponent()
for name in ["AppIcon", "AppIcon-Small", "mark"] {
    guard let image = NSImage(contentsOf: folder.appendingPathComponent("\(name).svg")),
          let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 1024, pixelsHigh: 1024,
                                     bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
                                     isPlanar: false, colorSpaceName: .deviceRGB,
                                     bytesPerRow: 0, bitsPerPixel: 0) else {
        fatalError("could not load \(name).svg")
    }
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    image.draw(in: NSRect(x: 0, y: 0, width: 1024, height: 1024))
    NSGraphicsContext.current?.flushGraphics()
    try rep.representation(using: .png, properties: [:])!
        .write(to: folder.appendingPathComponent("\(name).png"))
}
