// Decodes the DS version's films for films.py: decode_films FOLDER. For each *.mods it writes *.mods.bgra (pictures, 256 x 192, four bytes a dot) and *.mods.raw (sound, 16 bits, two channels).
// Needs the sources of LibMobiclip from MobiclipDecoder (github.com/Gericom/MobiclipDecoder), which are not in this repository. Windows, .NET Framework's own compiler:
//   csc /unsafe /platform:x64 /r:System.Drawing.dll /out:decode_films.exe decode_films.cs /recurse:LibMobiclip\*.cs
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using LibMobiclip.Containers.Mods;
using LibMobiclip.Codec.Mobiclip;
using LibMobiclip.Codec.Sx;
class DecodeFilms {
 static int Main(string[] args) {
  int bad = 0;
  foreach (string f in Directory.GetFiles(args[0], "*.mods"))
   using (var s = File.OpenRead(f)) using (var pictures = File.Create(f + ".bgra")) using (var sound = new BinaryWriter(File.Create(f + ".raw"))) {
    var film = new ModsDemuxer(s); var h = film.Header;
    var decoder = new MobiclipDecoder(h.Width, h.Height, MobiclipDecoder.MobiclipVersion.ModsDS);
    var channel = new SxDecoder[2]; for (int i = 0; i < 2; i++) channel[i] = new SxDecoder { Codebook = film.AudioCodebooks[i] };
    byte[] dots = new byte[256 * 192 * 4]; int c = 0, wrong = 0; short[] left = null;
    for (int j = 0; j < h.FrameCount; j++) {
     uint count; bool key; byte[] d = film.ReadFrame(out count, out key); decoder.Offset = 0; decoder.Data = d;
     using (Bitmap b = decoder.DecodeFrame()) {
      var r = b.LockBits(new Rectangle(0, 0, 256, 192), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb); Marshal.Copy(r.Scan0, dots, 0, dots.Length); b.UnlockBits(r); pictures.Write(dots, 0, dots.Length);
     }
     int at = decoder.Offset - 2 + ((d[1] & 128) != 0 ? 4 : 0);                          // the sound follows the picture
     for (int k = 0; k < count * 2; k++) {
      var a = channel[c]; a.Data = d; a.Offset = at; short[] z = a.Decode(); at = a.Offset;
      if (c == 0) left = z; else for (int i = 0; i < 128; i++) { sound.Write(left[i]); sound.Write(z[i]); }
      c ^= 1;
     }
     if (at > d.Length || at < d.Length - 3) wrong++;
    }
    Console.WriteLine("{0}: {1} pictures, {2} of unexpected size", Path.GetFileName(f), h.FrameCount, wrong); bad += wrong;
   }
  return bad == 0 ? 0 : 1;
 }
}
