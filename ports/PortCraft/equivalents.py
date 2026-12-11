"""Conservative aliases for the supported vanilla and Ore Dictionary references."""
import re

RENAMED = {
    "grass": "grass_block", "planks": "oak_planks", "log": "oak_log", "log2": "acacia_log",
    "leaves": "oak_leaves", "leaves2": "acacia_leaves", "sapling": "oak_sapling", "wool": "white_wool",
    "stonebrick": "stone_bricks", "brick_block": "bricks", "melon_block": "melon",
    "snow": "snow_block", "snow_layer": "snow", "hardened_clay": "terracotta",
    "stained_hardened_clay": "white_terracotta", "dye": "ink_sac", "reeds": "sugar_cane",
    "clay": "clay_ball", "netherStalkSeeds": "nether_wart", "yellow_flower": "dandelion",
    "red_flower": "poppy", "wood": "oak_log",
    "cloth": "white_wool", "blockClay": "clay", "seeds": "wheat_seeds", "ingotIron": "iron_ingot",
    "ingotGold": "gold_ingot", "lightStoneDust": "glowstone_dust", "redstoneRepeater": "repeater",
    "porkRaw": "porkchop", "porkCooked": "cooked_porkchop", "fishRaw": "cod",
    "fishCooked": "cooked_cod", "fish": "cod", "cooked_fished": "cooked_cod",
    "melon": "melon_slice", "rawBeef": "beef", "cookedBeef": "cooked_beef",
    "oreIron": "iron_ore", "oreGold": "gold_ore", "oreCoal": "coal_ore", "oreDiamond": "diamond_ore",
    "oreRedstone": "redstone_ore", "oreLapis": "lapis_ore", "oreEmerald": "emerald_ore",
    "blockIron": "iron_block", "blockGold": "gold_block", "blockDiamond": "diamond_block",
    "blockEmerald": "emerald_block", "dustRedstone": "redstone", "enderPearl": "ender_pearl",
    "workbench": "crafting_table", "brickBlock": "bricks", "cobblestoneWall": "cobblestone_wall",
    "netherQuartz": "quartz", "netherBrick": "nether_brick", "flintAndSteel": "flint_and_steel",
    "appleRed": "apple", "blazeRod": "blaze_rod", "goldNugget": "gold_nugget",
}
BLOCK_OVERRIDES = {"clay": "clay", "melon": "melon", "brick": "bricks"}
NUMERIC_164 = {
    "1": "Blocks.stone", "3": "Blocks.dirt", "4": "Blocks.cobblestone", "5": "Blocks.planks",
    "12": "Blocks.sand", "13": "Blocks.gravel", "14": "Blocks.gold_ore", "15": "Blocks.iron_ore",
    "16": "Blocks.coal_ore", "17": "Blocks.log", "20": "Blocks.glass", "35": "Blocks.wool",
    "264": "Items.diamond", "263": "Items.coal", "265": "Items.iron_ingot", "266": "Items.gold_ingot",
    "280": "Items.stick", "287": "Items.string", "288": "Items.feather", "289": "Items.gunpowder",
    "296": "Items.wheat", "331": "Items.redstone", "334": "Items.leather", "336": "Items.brick",
    "337": "Items.clay_ball", "348": "Items.glowstone_dust", "351": "Items.dye", "388": "Items.emerald",
}
VARIANTS = {
    "wool": ("white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray",
             "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"),
    "wood": ("oak", "spruce", "birch", "jungle"),
    "planks": ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak"),
    "log": ("oak", "spruce", "birch", "jungle"),
    "log2": ("acacia", "dark_oak"),
    "sand": ("sand", "red_sand"),
    "coal": ("coal", "charcoal"),
    "dye": ("ink_sac", "red_dye", "green_dye", "cocoa_beans", "lapis_lazuli", "purple_dye",
            "cyan_dye", "light_gray_dye", "gray_dye", "pink_dye", "lime_dye", "yellow_dye",
            "light_blue_dye", "magenta_dye", "orange_dye", "bone_meal"),
}
SUFFIXES = {"wool": "_wool", "wood": "_log", "planks": "_planks", "log": "_log", "log2": "_log"}
ORE_LISTS = {"ingot": "ingots", "gem": "gems", "nugget": "nuggets", "dust": "dusts",
             "ore": "ores", "block": "storage_blocks", "plate": "plates", "raw": "raw_materials"}
ORE_DIRECT = {
    "plankWood": "#minecraft:planks", "logWood": "#minecraft:logs", "slabWood": "#minecraft:wooden_slabs",
    "stairWood": "#minecraft:wooden_stairs", "stickWood": "#c:rods/wooden", "paneGlass": "#c:glass_panes",
}
VANILLA_REFERENCE = re.compile(
    r"(?:(?:net\.minecraft\.(?:init|item|block)\.)?)(Items?|Blocks?)\.([A-Za-z0-9_]+)(?:@([0-9]+))?"
)


def vanilla_alias(reference, items, modern_tags, source_version):
    if source_version == "1.6.4":
        number, separator, variant = reference.partition("@")
        if number in NUMERIC_164:
            reference = NUMERIC_164[number] + separator + variant
        reference = reference.removesuffix(".blockID").removesuffix(".itemID")
    match = VANILLA_REFERENCE.fullmatch(reference)
    if match:
        owner, raw, meta = match.groups()
        block = owner.startswith("Block")
        if meta not in (None, "0"):
            values = VARIANTS.get(raw, ())
            if len(meta) > 2 or int(meta) >= len(values):
                return None
            name = values[int(meta)] + SUFFIXES.get(raw, "")
        else:
            name = BLOCK_OVERRIDES.get(raw, RENAMED.get(raw, raw)) if block else RENAMED.get(raw, raw)
        return f"minecraft:{name}" if name in items else None

    ore_reference = reference.removeprefix("ore:")
    target = ORE_DIRECT.get(ore_reference)
    if not target:
        ore = re.fullmatch(r"(ingot|gem|nugget|dust|ore|block|plate|raw)([A-Z][A-Za-z]+)", ore_reference)
        if ore:
            material = re.sub(r"(?<!^)(?=[A-Z])", "_", ore[2]).lower()
            target = f"#c:{ORE_LISTS[ore[1]]}/{material}"
    return target if target and target[1:] in modern_tags else None
