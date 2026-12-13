package portcraft.runtime;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonNull;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.google.gson.JsonPrimitive;
import java.io.IOException;
import java.nio.file.Files;
import java.util.LinkedHashMap;
import java.util.Map;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.loader.api.ModContainer;
import net.fabricmc.loader.api.metadata.CustomValue;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;

public final class PortCraftRuntime implements ModInitializer {
    static final Map<Block, Integer> BLOCK_TINTS = new LinkedHashMap<>();
    private static final String CONTENT_KEY = "portcraft:content_v1";
    private static final ResourceKey<CreativeModeTab> INGREDIENTS = tab("ingredients");
    private static final ResourceKey<CreativeModeTab> BUILDING_BLOCKS = tab("building_blocks");

    @Override
    public void onInitialize() {
        for (var mod : FabricLoader.getInstance().getAllMods()) {
            var metadata = mod.getMetadata();
            if (!metadata.containsCustomValue(CONTENT_KEY)) {
                continue;
            }
            String namespace = metadata.getId();
            var content = readContent(mod, metadata.getCustomValue(CONTENT_KEY));
            for (var value : content.get("blocks").getAsJsonArray()) {
                registerBlock(namespace, value.getAsJsonObject());
            }
            if (content.has("block_tints")) {
                for (var tint : content.getAsJsonObject("block_tints").entrySet()) {
                    var block = BuiltInRegistries.BLOCK.getValue(Identifier.fromNamespaceAndPath(namespace, tint.getKey()));
                    BLOCK_TINTS.put(block, tint.getValue().getAsInt());
                }
            }
            if (content.has("mobs")) {
                PortCraftMobs.registerAll(namespace, content.getAsJsonArray("mobs"));
            }
            for (var value : content.get("items").getAsJsonArray()) {
                registerItem(namespace, value.getAsJsonObject());
            }
            if (content.has("adapter") && content.get("adapter").getAsString().equals("falling_meteors_2143")) {
                MeteorGameplay.install(namespace);
            }
            if (content.has("classic")) {
                ClassicGameplay.install(namespace, content.getAsJsonObject("classic"));
            }
        }
        ClassicBlocks.finishRegistration();
    }

    private static JsonObject readContent(ModContainer mod, CustomValue value) {
        if (value.getType() != CustomValue.CvType.STRING) {
            return toJson(value).getAsJsonObject();
        }
        var file = mod.findPath(value.getAsString()).orElseThrow();
        try (var reader = Files.newBufferedReader(file)) {
            return JsonParser.parseReader(reader).getAsJsonObject();
        } catch (IOException error) {
            throw new IllegalStateException("No se pudo leer el contenido de " + mod.getMetadata().getId(), error);
        }
    }

    private static JsonElement toJson(CustomValue value) {
        return switch (value.getType()) {
            case OBJECT -> {
                var object = new JsonObject();
                for (var field : value.getAsObject()) {
                    object.add(field.getKey(), toJson(field.getValue()));
                }
                yield object;
            }
            case ARRAY -> {
                var list = new JsonArray();
                for (var field : value.getAsArray()) {
                    list.add(toJson(field));
                }
                yield list;
            }
            case STRING -> new JsonPrimitive(value.getAsString());
            case NUMBER -> new JsonPrimitive(value.getAsNumber());
            case BOOLEAN -> new JsonPrimitive(value.getAsBoolean());
            case NULL -> JsonNull.INSTANCE;
        };
    }

    private static void registerBlock(String namespace, JsonObject definition) {
        var id = identifier(namespace, definition);
        var blockKey = ResourceKey.create(Registries.BLOCK, id);
        var props = BlockBehaviour.Properties.of()
            .setId(blockKey)
            .strength(definition.get("hardness").getAsNumber().floatValue(),
                      definition.get("resistance").getAsNumber().floatValue())
            .sound(sound(definition.get("sound").getAsString()))
            .lightLevel(state -> definition.get("light").getAsNumber().intValue());
        if (definition.get("requires_tool").getAsBoolean()) {
            props.requiresCorrectToolForDrops();
        }
        if (definition.has("friction")) {
            props.friction(definition.get("friction").getAsNumber().floatValue());
        }
        String device = device(definition);
        Block block;
        if (definition.has("classic_behavior")) {
            block = ClassicBlocks.create(definition.get("classic_behavior").getAsString(), namespace, props, definition);
        } else if (device.equals("meteor")) {
            block = new MeteorGameplay.MeteorRock(props, namespace);
        } else if (!device.isEmpty()) {
            block = new MeteorGameplay.DeviceBlock(props, namespace, device);
        } else if (definition.has("stairs") && definition.get("stairs").getAsBoolean()) {
            block = new MeteorGameplay.SlipperyStair(props);
        } else {
            block = new Block(props);
        }
        Registry.register(BuiltInRegistries.BLOCK, blockKey, block);
        var item = new BlockItem(block, itemProperties(id, definition).useBlockDescriptionPrefix());
        item.registerBlocks(Item.BY_BLOCK, item);
        Registry.register(BuiltInRegistries.ITEM, id, item);
        CreativeModeTabEvents.modifyOutputEvent(BUILDING_BLOCKS).register(output -> output.accept(item));
    }

    private static void registerItem(String namespace, JsonObject definition) {
        var id = identifier(namespace, definition);
        var properties = itemProperties(id, definition);
        MeteorEquipment.configure(properties, id, definition);
        String device = device(definition);
        Item item;
        if (definition.has("classic_behavior")) {
            item = ClassicGameplay.createItem(namespace, id.getPath(), definition.get("classic_behavior").getAsString(), properties);
        } else {
            item = device.isEmpty() ? new Item(properties) : new MeteorGameplay.DeviceItem(properties, namespace, device);
        }
        Registry.register(BuiltInRegistries.ITEM, id, item);
        var category = definition.has("armor") || definition.has("tool") ? tab("combat") :
            definition.has("nutrition") ? tab("food_and_drinks") : INGREDIENTS;
        CreativeModeTabEvents.modifyOutputEvent(category).register(output -> output.accept(item));
    }

    private static String device(JsonObject definition) {
        return definition.has("device") ? definition.get("device").getAsString() : "";
    }

    private static Item.Properties itemProperties(Identifier id, JsonObject definition) {
        return new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id))
            .stacksTo(definition.get("stack").getAsNumber().intValue());
    }

    private static Identifier identifier(String namespace, JsonObject definition) {
        return Identifier.fromNamespaceAndPath(namespace, definition.get("id").getAsString());
    }

    private static ResourceKey<CreativeModeTab> tab(String name) {
        return ResourceKey.create(Registries.CREATIVE_MODE_TAB, Identifier.withDefaultNamespace(name));
    }

    private static SoundType sound(String name) {
        return switch (name) {
            case "stone" -> SoundType.STONE;
            case "metal" -> SoundType.METAL;
            case "wood" -> SoundType.WOOD;
            case "sand" -> SoundType.SAND;
            case "wool" -> SoundType.WOOL;
            default -> throw new IllegalArgumentException("Sonido de bloque desconocido: " + name);
        };
    }
}
