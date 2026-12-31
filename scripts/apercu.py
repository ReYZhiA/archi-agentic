"""Generate the visual comparison and textured GLB from the existing metric model."""
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import cv2
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from mur_p5 import texture_brique, texture_moellons

root = Path(__file__).resolve().parents[1]
out = root / 'rendus'
model = root / 'modele'
neutral = (242, 240, 233)
ink = (39, 43, 41)


def font(size, bold=False):
    style = 'Bold' if bold else 'Regular'
    return ImageFont.truetype(f'/usr/share/fonts/truetype/open-sans/OpenSans-{style}.ttf', size)


def paste_model(sheet, image, box):
    image = image.convert('RGBA')
    image = image.crop(image.getchannel('A').getbbox())
    x, y, w, h = box
    image.thumbnail((w, h), Image.Resampling.LANCZOS)
    sheet.paste(image, (x + (w-image.width)//2, y + (h-image.height)//2), image)


def board(photo, matched, oblique):
    sheet = Image.new('RGB', (1800, 1420), neutral)
    draw = ImageDraw.Draw(sheet)
    draw.text((64, 34), 'La Laverie', fill=ink, font=font(64, True))
    draw.text((66, 122), 'Bocard  /  Architectural reconstruction', fill=ink, font=font(28))
    draw.line((64, 187, 1736, 187), fill=(164, 162, 151), width=2)
    paste_model(sheet, oblique, (92, 207, 1616, 572))
    draw.text((64, 798), 'Three-quarter view', fill=ink, font=font(29, True))
    draw.text((64, 844), 'Gable and masonry finishes use photos 9 and 5. Roof finishes are sampled from photos 8 and 10.', fill=ink, font=font(24))
    # Identical crops from the original and calibrated render preserve perspective and scale.
    crop = (26, 245, 804, 583)
    tile = (822, 357)
    photo = photo.resize((2016,1512),Image.Resampling.LANCZOS)
    photo = photo.crop(tuple(2*v for v in crop)).resize(tile,Image.Resampling.LANCZOS)
    matched = matched.crop(tuple(2*v for v in crop)).resize(tile,Image.Resampling.LANCZOS)
    sheet.paste(photo,(64,916))
    studio = Image.new('RGB',tile,(223,222,215))
    studio.paste(matched,(0,0),matched)
    sheet.paste(studio,(914,916))
    for x,label in [(64,'Site photograph'),(914,'Model from the same camera')]:
        draw.text((x,1290),label,font=font(29,True),fill=ink)
    draw.text((64,1350),'Source: Bocard.pdf, page 9',font=font(23),fill=(83,86,80))
    draw.text((914,1350),'Compare the roof ridges, door and windows.',font=font(23),fill=(83,86,80))
    sheet.save(out/'Bocard-preview.jpg',quality=94,subsampling=0,optimize=True)


def sample_roof(doc, page, corners, size, path):
    raw = doc.extract_image(doc[page-1].get_images()[0][0])['image']
    source = Image.open(io.BytesIO(raw)).convert('RGB')
    pixels = np.float32(corners) * (source.width/900)
    w,h = size
    target = np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])
    H = cv2.getPerspectiveTransform(pixels,target)
    patch = cv2.warpPerspective(np.asarray(source),H,(w,h),flags=cv2.INTER_CUBIC)
    Image.fromarray(patch).save(path,quality=95,subsampling=0)


def rectify(photo, camera, facade, path):
    width, height = facade
    # Ground and eave points lie in the same facade plane as the ridge.
    plane = np.float64([[0,height,0],[width,height,0],[width,0,0],[0,0,0]])
    R = np.asarray(camera['R'])
    t = np.asarray(camera['t'])
    camera_points = plane @ R.T + t
    pixels = camera_points[:,:2] / camera_points[:,2,None] * camera['f'] + np.asarray(camera['resolution'])/2
    w = 2048
    h = round(w*height/width)
    uv = np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])
    H = cv2.getPerspectiveTransform(np.float32(pixels), uv)
    image = cv2.warpPerspective(np.asarray(photo),H,(w,h),flags=cv2.INTER_CUBIC)
    Image.fromarray(image).save(path,quality=95,subsampling=0)


if __name__ == '__main__':
    data = json.loads((model/'releve.json').read_text())
    camera = json.loads((model/'ajustement.json').read_text())['camera']
    with fitz.open(root/data['source']) as doc:
        raw = doc.extract_image(doc[8].get_images()[0][0])['image']
    photo = Image.open(io.BytesIO(raw)).convert('RGB')
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        with fitz.open(root/data['source']) as doc:
            sample_roof(doc,8,[(391,232),(702,218),(818,339),(278,343)],(1100,670),temp/'grey.jpg')
            sample_roof(doc,10,[(445,317),(581,317),(617,391),(417,388)],(760,580),temp/'rust.jpg')
            a2 = json.loads((model/'laverie.json').read_text())
            if 'reperes_mur_p5' in a2:
                raw_wall = doc.extract_image(doc[4].get_images()[0][0])['image']
                wall = np.asarray(Image.open(io.BytesIO(raw_wall)).convert('RGB'))
                Image.fromarray(texture_brique(wall,a2)).save(temp/'brique.jpg',quality=95,subsampling=0)
                Image.fromarray(texture_moellons(wall,a2)).save(temp/'moellons.jpg',quality=95,subsampling=0)
        measures = data['mesurees']
        rectify(photo,camera,(measures['largeur_pignon'],measures['hauteurs_p9']['milieu']),temp/'gable.jpg')
        subprocess.run(['blender','-b',str(model/'Bocard.blend'),'--python-exit-code','1',
                        '-P',str(root/'scripts/rendre_apercu.py'),'--',str(temp)],check=True)
        board(photo,Image.open(temp/'matched.png'),Image.open(temp/'overview.png'))
