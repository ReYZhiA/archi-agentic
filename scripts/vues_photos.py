import bpy,os
def sortie(s,root,camera,general,plan,terrain,readme,height):
    cams={'ensemble':general,'plan':plan,
          'bois':camera('H • accès et trémie',(-1.85,-6.8,15.4),(-5,-12,11),12.8),
          'mur':camera('I • depuis le talus',(.5,1.3,14.4),(11,12,5.5),20),
          'halle':camera('L • long pan et parvis',(44,10,1),(24,38,19),40),
          'cour':camera('B-C • cour sud',(39,-12,2.3),(14,-25,11),29)}
    for label,pos,aim in [('aval',(-4.52,-7.39,17.04),(.38,-6.85,15.52)),('amont',(2.25,-5.62,17.02),(-3.76,-6.8,15.52))]:
        cam=camera('H • vers '+label,aim,tuple(a-b for a,b in zip(pos,aim)),10)
        cam.data.type='PERSP';cam.data.lens=18;cams[label]=cam
    s.camera=cams['bois']
    s.cycles.samples=16
    readme.write("""
Révision photographique • 17 vues complémentaires
H • Lames dans le sens de la longueur et plats en travers. Largeur de 2,50 m reprise à la trémie. Longueur 6,35 m, coude, pointe, calepinage, fixations et appuis proposés. Le volume voisin conservé ferme la perspective aval.
I • Sol ajusté au seuil du modèle. La hauteur du mur en retour et le fond du talus restent hypothétiques.
L • Bande au pied des baies, remontée amont, contrebas vers le bâtiment voisin.
B–E • Raccord vers le chemin interpolé. F–G et K • Relief derrière la végétation à relever.
Le masque du terrain agit uniquement sur le massif principal. Les murs estimés sont en collection 05.
""")
    s.render.filepath='//../rendus/H-detail.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'modele/Bocard-terrain-photos.blend'))
    for k in os.getenv('VUES','bois mur aval amont ensemble plan halle cour').split():
        s.camera=cams[k];s.render.filepath='/tmp/rev-'+k+'.png'
        s.render.resolution_percentage=int(os.getenv('TAILLE','100'))
        bpy.ops.render.render(write_still=True)
