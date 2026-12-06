# EXAMPLE (007 v4 road): layer recipe = base scan -> multiply groove w/ broken edges -> sparse marks -> shoulder -> hard edge lines with holes; export + snapshot + .kra
# v4b circuit road, to Opus v4 direction (b) (look/opus-v4-direction.md):
# ink shoulder x0-94 / 929-1023 (#1d2436 @60%), paper white edge line x95-108 / 915-928 (#f4f1ea, 6% 1px holes, 2-3 chips),
# no centre line, crack-free graded asphalt (clean_asphalt.py), groove multiply #ececec x312-711 + blotchy edges,
# 5 tyre/hover marks only (hard brush, stepped taper, never paired at tread width).
# Sources: FIA App. O 7.6, FIM 4.11 (white edge lines), PiBoSo/AC (groove darker, grid/start as decals).
import asyncio,random
from kp import KP
W=1024
LINES=[(95,14),(915,14)]
HARD="c) Pencil-2"
async def batch(k,ops):
    for i in range(0,len(ops),200): await k.t("batch",operations=ops[i:i+200])
async def main():
    async with KP() as k:
        for _ in range(3):
            try: await k.t("document_close",save=False)
            except Exception: pass
        await k.t("document_new",width=W,height=W,name="track_v4b",background="#56595d")
        await k.t("import_image",path="ph/asphalt_graded.png",fit="stretch",name="base")
        # groove: rubbered central band, multiply #ececec (~-7%), hard blotches on its edges (no smooth gradient)
        await k.t("create_layer",name="groove")
        # v4c: no straight core edge (it read as lane lines at speed in w44) -> core 336-687, then dithered hard blotches
        await k.t("draw_shapes",shapes=[{"type":"rect","x":336,"y":0,"width":352,"height":W,"color":"#ececec"}],layer="groove")
        rnd=random.Random(21); ops=[]
        for (x0,x1,p) in ((312,335,0.85),(712-24,711,0.0),(288,311,0.5),(712,735,0.5),(264,287,0.2),(736,759,0.2)):
            if p==0: continue
            y=0
            while y<W:
                s=rnd.uniform(6,14); x=rnd.uniform(x0,x1)
                if rnd.random()<p:
                    ops.append({"tool":"brush_stroke","args":{"points":[[x,y],[x+rnd.uniform(-3,3),y+rnd.uniform(4,16)]],"preset":HARD,"size":s,"color":"#ececec","opacity":1.0,"layer":"groove"}})
                y+=rnd.uniform(4,9)
        for (x0,x1) in ((688,711),):
            y=0
            while y<W:
                s=rnd.uniform(6,14); x=rnd.uniform(x0,x1)
                if rnd.random()<0.85:
                    ops.append({"tool":"brush_stroke","args":{"points":[[x,y],[x+rnd.uniform(-3,3),y+rnd.uniform(4,16)]],"preset":HARD,"size":s,"color":"#ececec","opacity":1.0,"layer":"groove"}})
                y+=rnd.uniform(4,9)
        await batch(k,ops)
        await k.t("update_layer",layer="groove",blend_mode="multiply")
        # tyre / hover marks: 3 long + 2 short, |d|<=4 m (x231-792), stepped taper
        await k.t("create_layer",name="marks"); ops=[]
        rnd=random.Random(8)
        specs=[(270,7,280,"#3a3d41",0.25),(505,8,340,"#3a3d41",0.25),(668,6,220,"#3a3d41",0.25),(390,10,110,"#34373b",0.30),(760,9,80,"#34373b",0.30)]
        for x,w,L,col,op in specs:
            y0=rnd.uniform(0,W); n=8
            pts=[[x+4*__import__('math').sin(i/n*3.14),y0+L*i/n] for i in range(n+1)]
            for i in range(n):
                taper=min(i,n-1-i)
                sz=max(2,w-2*max(0,2-taper))
                for dy in (0,-W):  # wrap across the tile seam
                    p=[[pts[i][0],pts[i][1]+dy],[pts[i+1][0],pts[i+1][1]+dy]]
                    if p[1][1]>=0 and p[0][1]<=W:
                        ops.append({"tool":"brush_stroke","args":{"points":p,"preset":HARD,"size":sz,"color":col,"opacity":1.0,"layer":"marks"}})
        await batch(k,ops)
        await k.t("update_layer",layer="marks",opacity=0.27)
        # ink shoulder outside the white lines
        await k.t("create_layer",name="shoulder")
        await k.t("draw_shapes",shapes=[{"type":"rect","x":0,"y":0,"width":95,"height":W,"color":"#1d2436"},
                                        {"type":"rect","x":929,"y":0,"width":95,"height":W,"color":"#1d2436"}],layer="shoulder")
        await k.t("update_layer",layer="shoulder",opacity=0.60)
        # white edge lines, hard edges; ~6% 1px holes + 2-3 chips per line
        await k.t("create_layer",name="lines")
        await k.t("draw_shapes",shapes=[{"type":"rect","x":x,"y":0,"width":w,"height":W,"color":"#f4f1ea"} for x,w in LINES],layer="lines")
        rnd=random.Random(5); ops=[]
        for x,w in LINES:
            for _ in range(430):
                px=x+rnd.uniform(0.5,w-0.5); py=rnd.uniform(0,W)
                ops.append({"tool":"brush_stroke","args":{"points":[[px,py],[px+0.4,py+0.4]],"preset":HARD,"size":1.3,"eraser":True,"layer":"lines","opacity":1.0}})
            for _ in range(rnd.choice((2,3))):
                px=x+rnd.uniform(1,w-1); py=rnd.uniform(20,W-20)
                ops.append({"tool":"brush_stroke","args":{"points":[[px,py],[px+rnd.uniform(-2,2),py+rnd.uniform(2,4)]],"preset":HARD,"size":rnd.uniform(3,6),"eraser":True,"layer":"lines","opacity":1.0}})
        await batch(k,ops)
        await k.t("export_image",path="track_albedo_v4b.png",full_canvas=True)
        open("snap_track_v4b.png","wb").write(await k.t("canvas_snapshot",max_size=768))
        await k.t("save_document",path="track_v4b.kra")
asyncio.run(main())
