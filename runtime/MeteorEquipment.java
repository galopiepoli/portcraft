package portcraft.runtime;

import java.util.Map;
import com.google.gson.JsonObject;
import net.minecraft.core.registries.Registries;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.item.component.CookingFuel;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAssets;

final class MeteorEquipment {
    private MeteorEquipment() {}

    static void configure(Item.Properties properties, Identifier id, JsonObject definition) {
        if (definition.has("nutrition")) {
            properties.food(new FoodProperties.Builder().nutrition(definition.get("nutrition").getAsNumber().intValue())
                .saturationModifier(0.3F).build());
        }
        if (definition.has("fuel")) {
            properties.component(DataComponents.COOKING_FUEL, new CookingFuel(
                ResourceKey.create(Registries.CONTEXT_INT_PROVIDER,
                    Identifier.fromNamespaceAndPath(id.getNamespace(), "cooking/kreknorite_time")),
                ResourceKey.create(Registries.CONTEXT_FLOAT_PROVIDER,
                    Identifier.withDefaultNamespace("cooking/speed_default"))));
        }
        if (!definition.has("material")) {
            return;
        }
        String family = definition.get("material").getAsString();
        var repair = TagKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(id.getNamespace(), family + "_repair"));
        if (definition.has("armor")) {
            int durability, enchantability, helmet, chest, legs, boots;
            if (family.equals("frezarite")) {
                durability = 7; enchantability = 20; helmet = 2; chest = 5; legs = 3; boots = 1;
            } else if (family.equals("kreknorite")) {
                durability = 40; enchantability = 10; helmet = 3; chest = 8; legs = 6; boots = 3;
            } else {
                durability = 36; enchantability = 15; helmet = 2; chest = 7; legs = 5; boots = 2;
            }
            var equipment = ResourceKey.create(EquipmentAssets.ROOT_ID,
                Identifier.fromNamespaceAndPath(id.getNamespace(), family));
            var material = new ArmorMaterial(durability, Map.of(
                ArmorType.HELMET, helmet, ArmorType.CHESTPLATE, chest,
                ArmorType.LEGGINGS, legs, ArmorType.BOOTS, boots),
                enchantability, SoundEvents.ARMOR_EQUIP_IRON, 0, 0, repair, equipment);
            properties.humanoidArmor(material, ArmorType.valueOf(definition.get("armor").getAsString().toUpperCase(java.util.Locale.ROOT)));
            return;
        }
        boolean cold = family.equals("frezarite");
        var material = new ToolMaterial(cold ? BlockTags.INCORRECT_FOR_IRON_TOOL : BlockTags.INCORRECT_FOR_DIAMOND_TOOL,
            cold ? 225 : 900, cold ? 7.0F : 10.0F, 2.0F, cold ? 20 : 15, repair);
        switch (definition.get("tool").getAsString()) {
            case "sword" -> properties.sword(material, 3, -2.4F);
            case "pickaxe" -> properties.pickaxe(material, 1, -2.8F);
            case "axe" -> properties.axe(material, 5, -3.0F);
            case "shovel" -> properties.shovel(material, 1.5F, -3.0F);
            case "hoe" -> properties.hoe(material, -2, 0);
            default -> throw new IllegalArgumentException("Tipo de herramienta inválido: " + id);
        }
    }
}
