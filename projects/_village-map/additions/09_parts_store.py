# One of every part, kept far away from the village where no camera looks, so every story can use it.
exec(open(PARTS).read())
have = {re.sub(r"^decor_|_\d+$", "", o.name) for o in bpy.data.objects}; n = 0
have = {re.sub(r"_\d+$", "", re.sub(r"^decor_", "", o.name)) for o in bpy.data.objects}
for k in KIND:
    if k in have: continue
    place(KIND[k], f"decor_{k}_001", "Decor", (900 + (n % 12) * 9, 900 + n // 12 * 9, 0), 0, 1); n += 1
print("PARTS", n, len(KIND))
