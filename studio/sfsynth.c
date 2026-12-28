// sfsynth FONT.sf2 EVENTS.txt OUT.f32 SECONDS : plays a list of notes with a SoundFont, writes 48 kHz stereo float.
// EVENTS lines, sorted by time: "t n ch key vel" note on | "t f ch key 0" note off | "t p ch program bank" | "t v ch vol(0-1) pan(0-1)"
#define TSF_IMPLEMENTATION
#include "../vendor/tsf.h"
#include <stdio.h>
int main(int c, char **a) {
  if (c < 5) return 2;
  tsf *f = tsf_load_filename(a[1]); FILE *e = fopen(a[2], "r"), *o = fopen(a[3], "wb"); if (!f || !e || !o) return 1;
  tsf_set_output(f, TSF_STEREO_INTERLEAVED, 48000, 0); tsf_set_max_voices(f, 256);
  long pos = 0, end = (long)(atof(a[4]) * 48000); static float b[2048]; double t, y, z; char k; int ch;
  int more = fscanf(e, "%lf %c %d %lf %lf", &t, &k, &ch, &y, &z) == 5;
  while (pos < end) {
    while (more && t * 48000 <= pos) {
      if (k == 'n') tsf_channel_note_on(f, ch, (int)y, (float)z);
      if (k == 'f') tsf_channel_note_off(f, ch, (int)y);
      if (k == 'p') tsf_channel_set_bank_preset(f, ch, ch == 9 ? 128 : (int)z, (int)y);
      if (k == 'v') { tsf_channel_set_volume(f, ch, (float)y); tsf_channel_set_pan(f, ch, (float)z); }
      more = fscanf(e, "%lf %c %d %lf %lf", &t, &k, &ch, &y, &z) == 5;
    }
    int n = 256; if (pos + n > end) n = (int)(end - pos);
    tsf_render_float(f, b, n, 0); fwrite(b, 8, n, o); pos += n;
  }
  fclose(o); tsf_close(f); return 0;
}
