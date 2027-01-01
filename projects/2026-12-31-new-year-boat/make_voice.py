"""Takes of each line with the made-up narrator woman-a, in a calm warm style."""
import sys
from pathlib import Path
import soundfile as sf, torch
from voxcpm import VoxCPM
H=Path(__file__).resolve().parent; R=H.parent.parent; sys.path.insert(0,str(R/"tools"))
from khmer_voice import trim
m=VoxCPM.from_pretrained(str(R/"tools/models/voxcpm2"),load_denoiser=False,local_files_only=True,optimize=False); r=m.tts_model.sample_rate
for n,l in enumerate(filter(None,(H/"script.txt").read_text(encoding="utf-8").splitlines()),1):
    for s in (1,2,3):
        torch.manual_seed(s*100+n)
        w=trim(m.generate(text=f"(calm, warm, gentle and slow, a kind blessing){l}",reference_wav_path=str(R/"voices/woman-a.wav"),cfg_value=2.0,inference_timesteps=12),r)
        sf.write(H/f"drafts/takes/{n}-{s}.wav",w,r); print(n,s,round(len(w)/r,2),flush=True)
