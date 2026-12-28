"""Makes the small web copies in /media from the full pictures in the repo.
Run from the repo root: python3 tools/site/media.py"""
from PIL import Image, ImageOps
from concurrent.futures import ProcessPoolExecutor
import os, glob
A="marketing/stories/art/"
Y="images/rentals/marbella/yachts/"
SRC={
 "stmoritz":A+"ski-stmoritz-terrace.jpg","aperol":A+"ski-aperol-terrace.jpg","glacier":A+"ski-glacier-dinner.jpg",
 "skirun":A+"ski-champagne-run.jpg","jetcoat":A+"ski-jet-coat.jpg","jetwagon":A+"ski-jet-gwagon.jpg","alps2":"images/lp/ski-alps.jpg",
 "yellow911":A+"ski-yellow-porsche.jpg","fairway":A+"golf-aerial-fairway.jpg","cartsky":A+"golf-cart-sky.jpg","cartview":A+"golf-cart-view.jpg",
 "palm911":A+"golf-porsche-palm.jpg","polo911":A+"golf-porsche-polo.jpg","tee":A+"golf-practice-tee.jpg","race":A+"race-abu-dhabi.jpg",
 "car":"images/lifestyle/car.jpg","palazzo":"images/lifestyle/palazzo.jpg","table":"images/lifestyle/table.jpg","bow":"images/lifestyle/yacht.jpg",
 "jet":"images/jets/jet.jpg","dive":"images/referral/hero.jpg","aspen":"images/winter/aspen.jpg","chalet":"images/winter/chalet.jpg",
 "coast":"gallery/anders-jilden-cYrMQA7a3Wc-unsplash.jpg","como":"gallery/dario-morandotti-KjEaFAex1B4-unsplash.jpg","cove":"gallery/kristine-zale-macro-viewpoint-EZT6qusWOBQ-unsplash.jpg",
 "amalfi":"images/prop5-main.jpg","sicily":"images/prop18-main.jpg","cyprus":"images/lp/cyprus.jpg","habitat":"images/habitat/full/view-06.jpg",
 "marbella-pool":"images/rentals/marbella/benalmadena-infinite-views-card.jpg","marbella-villa":"images/rentals/marbella/estepona-puerto-banus-1.jpg",
 "ferretti":Y+"ferretti-680-1.jpg","deck":Y+"ferretti-680-2.jpg","maiora":Y+"maiora-26-dp-1.jpg","maiora2":Y+"maiora-26-dp-2.jpg","predator":Y+"predator-72-2.jpg","sundeck":Y+"astondoa-zoa-2.jpg","evening":Y+"sessa-marine-54-3.jpg",
}
for f in glob.glob("images/destinations/*.jpg"): SRC["d-"+os.path.basename(f)[:-4]]=f
for f in glob.glob("images/prop*-main.jpg"): SRC["h-"+os.path.basename(f)[4:-9]]=f
def one(kv):
    n,p=kv; im=ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    for tag,w in (("",1600),("-s",760)):
        c=im.copy(); c.thumbnail((w,w*1.4)); c.save(f"media/{n}{tag}.webp",quality=76 if tag=="" else 72,method=5)
if __name__=="__main__":
    with ProcessPoolExecutor() as ex: list(ex.map(one,SRC.items()))
    # sharing picture, made from the lake house
