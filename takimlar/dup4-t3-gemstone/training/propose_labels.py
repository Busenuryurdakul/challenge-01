"""Önerileri ayrı dizine yazar. İncelenmeden eğitim etiketi olarak kullanmayın."""
import argparse
import json
from pathlib import Path
import cv2
from vision.runtime import NAMES, detect, session


def propose(model, images, dest):
    paths = sorted(p for p in images.iterdir() if p.suffix.lower() in (".png",".jpg",".jpeg"))
    if not paths or len({p.stem for p in paths}) != len(paths):
        raise ValueError("Eksik görüntü veya çakışan dosya adı")
    engine = session(model)
    dest.mkdir(parents=True, exist_ok=False)
    with (dest / "review.jsonl").open("x") as log:
        for path in paths:
            img = cv2.imread(str(path))
            if img is None:
                raise ValueError(path)
            h, w = img.shape[:2]
            boxes = detect(engine, img)
            with (dest / (path.stem + ".txt")).open("x") as label:
                for box in boxes:
                    l,t,r,b = box["bbox"]
                    print(NAMES.index(box["name"]), (l+r)/(2*w), (t+b)/(2*h),
                          (r-l)/w, (b-t)/h, file=label)
            print(json.dumps(dict(image=path.name, reviewed=False, proposals=boxes)), file=log)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model")
    parser.add_argument("images", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    propose(args.model, args.images, args.dest)
