"""Ah Leap's own Lok Lak shop: the second noodle shop, across the road from the night market, with his street kitchen in front. The same kitchen as the ready
set "streetshop_kitchen" of the first Ah Leap video. Place name in stories: loklak_shop. Run once, after 15_khmer_lights.py."""
exec(open(PARTS).read()); R2.seed(1616); save_list(); n_ = [1600]; S = get("spot_shop_noodle_2").location
def part(k, x, z, turn=0, up=0, s=1):      # x and z as in a story: 0, 0 is where the people stand, minus z is towards the shop
    n_[0] += 1; o = place(KIND[k], f"decor_{k}_{n_[0]}", "Decor", (S.x + x, S.y - z, S.z + up), math.radians(turn), s); bpy.context.view_layer.update(); return o
high = lambda o: max((o.matrix_world @ v.co).z for v in o.data.vertices) - S.z
get("decor_bin_001").location.x -= 1.1; get("decor_aboard_013").location.x += .75
part("fridge", -2.45, -2.3); c = part("counter", -1.35, -1.75); part("stove", .15, -1.75); h = high(c); part("food_rice", -1.35, -1.75, 0, h); part("food_fruit", -.8, -1.75, 0, h)
part("bulb_string", -.9, -1.95); part("speaker", -2.75, -.95, 24); part("board_menu", 2.75, -2.1, -22)
t = part("table_folding", 1.75, -1.75); h = high(t); part("food_drinks", 1.55, -1.75, 0, h); part("food_rice", 2.0, -1.75, 0, h)
for x, z, a in ((1.1, -1.15, 10), (2.35, -1.2, -15)): part("stool_plastic", x, z, a)
for e in (-1, 1): part("star_khmer", e * 3.05, -2.75, 0, 0, .8)
for d in [d for d in bpy.data.meshes if d.users == 0]: bpy.data.meshes.remove(d)
print("LOKLAK", n_[0] - 1600)
