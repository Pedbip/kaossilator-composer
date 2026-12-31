"""Exercise actual Web Audio playback offline in a local Chromium browser, without audio hardware."""

import base64
import sys
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright


def check_bank(browser, filename, output):
    page = browser.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(Path(filename).resolve().as_uri(), timeout=60000)
    assert page.evaluate("document.body.scrollWidth") == 390
    if filename == "Kaossilator.html":
        labels = page.evaluate(
            """() => [51,55,57,59].map(p=>[.49,.5].map(y=>touchLabel({p,k:60,scale:'ION'},0,y)))"""
        )
        assert labels[0][0].startswith("Cm7") and labels[1][1].startswith("C5 ")
        for low, high in labels[2:]:
            assert low.startswith("Cm7") and high.startswith("Cmaj7")
    clips = []
    for p in range(100):
        channels = page.evaluate(
            """async p=>{
          ctx=new OfflineAudioContext(2,44100*3,44100);
          master=ctx.createGain();master.connect(ctx.destination);
          let buf=await load(p,60),c={p,k:60,gate:-1,scale:'ION'};
          for(let i=0;i<3;i++){
            let v=startVoice(c,buf,i*.5,.5,i*.55);
            release(v,i*.55+.47);
          }
          let g=startVoice({...c,scale:'OFF'},buf,0,.2,1.7);
          for(let i=1;i<=48;i++)moveVoice(g,1-Math.abs(i/24-1),.2+.6*i/48,1.7+i*.024);
          release(g,2.88);
          let out=await ctx.startRendering();
          return [0,1].map(i=>{
            const samples=out.getChannelData(i), bytes=new Uint8Array(samples.buffer);
            let bin='';for(let j=0;j<bytes.length;j+=8192)bin+=String.fromCharCode(...bytes.subarray(j,j+8192));
            return btoa(bin)
          });
        }""",
            p,
        )
        a = np.column_stack(
            [np.frombuffer(base64.b64decode(c), "<f4") for c in channels]
        )
        assert np.isfinite(a).all() and np.max(abs(a)) < 1 and np.std(a) > 1.0e-6, (
            p,
            abs(a).max(),
        )
        clips.append(a)
    assert not errors, errors
    print(
        filename,
        "100 presets, 300 notes and 100 sweeps passed. Peak",
        np.max(abs(np.asarray(clips))),
    )
    np.save(output, np.array(clips))
    page.close()


if __name__ == "__main__":
    with sync_playwright() as q:
        b = q.chromium.launch(executable_path=sys.argv[1], headless=True)
        if Path("output/ko13.html").exists():
            check_bank(b, "output/ko13.html", "output/old_web.npy")
        check_bank(b, "Kaossilator.html", "output/new_web.npy")
        b.close()
