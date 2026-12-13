package portcraft.runtime;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.animal.feline.Cat;
import net.minecraft.world.entity.animal.pig.Pig;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.monster.spider.Spider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.TypedEntityData;
import net.minecraft.world.level.Level;

final class PortCraftMobs {
    static final List<EntityVisual> VISUALS = new ArrayList<>();

    record EntityVisual(EntityType<?> type, String kind, Identifier skin) {}

    private PortCraftMobs() {}

    static void registerAll(String namespace, JsonArray definitions) {
        for (var raw : definitions) {
            var definition = raw.getAsJsonObject();
            var id = Identifier.fromNamespaceAndPath(namespace, definition.get("id").getAsString());
            String kind = definition.get("kind").getAsString();
            boolean passive = kind.equals("kitten") || kind.equals("imp");
            var category = passive ? MobCategory.CREATURE : MobCategory.MONSTER;
            EntityType<?> entity = switch (kind) {
                case "kitten" -> register(definition, id, category, CometKitty::new, Cat.createAttributes());
                case "alien" -> register(definition, id, category, AlienCreeper::new, Creeper.createAttributes());
                case "nitro" -> register(definition, id, category, NitroCreeper::new, Creeper.createAttributes());
                case "spider", "spider_baby" -> register(definition, id, category, HeatSpider::new, Spider.createAttributes());
                case "hellfish" -> register(definition, id, category, Hellfish::new, Silverfish.createAttributes());
                case "imp" -> register(definition, id, category, Imp::new, Pig.createAttributes());
                default -> throw new IllegalArgumentException("Tipo de criatura desconocido: " + kind);
            };
            VISUALS.add(new EntityVisual(entity, kind, Identifier.parse(definition.get("skin").getAsString())));
            if (definition.get("nether").getAsBoolean()) {
                BiomeModifications.addSpawn(BiomeSelectors.foundInTheNether(), category, entity,
                    passive ? 8 : 6, 1, passive ? 3 : 2);
            }
            var eggId = Identifier.fromNamespaceAndPath(namespace, id.getPath() + "_spawn_egg");
            var egg = new SpawnEggItem(new Item.Properties().setId(ResourceKey.create(Registries.ITEM, eggId))
                .component(DataComponents.ENTITY_DATA, TypedEntityData.of(entity, new net.minecraft.nbt.CompoundTag())));
            Registry.register(BuiltInRegistries.ITEM, eggId, egg);
            CreativeModeTabEvents.modifyOutputEvent(ResourceKey.create(Registries.CREATIVE_MODE_TAB,
                Identifier.withDefaultNamespace("spawn_eggs"))).register(output -> output.accept(egg));
        }
    }

    private static <T extends LivingEntity> EntityType<T> register(JsonObject spec, Identifier id, MobCategory category,
        EntityType.EntityFactory<T> factory, AttributeSupplier.Builder attributes) {
        var key = ResourceKey.create(Registries.ENTITY_TYPE, id);
        var builder = EntityType.Builder.of(factory, category)
            .sized(spec.get("width").getAsFloat(), spec.get("height").getAsFloat()).clientTrackingRange(8);
        if (spec.get("nether").getAsBoolean()) builder.fireImmune();
        var registered = Registry.register(BuiltInRegistries.ENTITY_TYPE, key, builder.build(key));
        attributes.add(Attributes.MAX_HEALTH, spec.get("health").getAsDouble());
        if (spec.has("damage")) attributes.add(Attributes.ATTACK_DAMAGE, spec.get("damage").getAsDouble());
        if (spec.has("speed")) attributes.add(Attributes.MOVEMENT_SPEED, spec.get("speed").getAsDouble());
        FabricDefaultAttributeRegistry.register(registered, attributes);
        return registered;
    }

    static EntityType<?> type(String namespace, String id) {
        var key = Identifier.fromNamespaceAndPath(namespace, id);
        return BuiltInRegistries.ENTITY_TYPE.containsKey(key) ? BuiltInRegistries.ENTITY_TYPE.getValue(key) : null;
    }

    private static final class CometKitty extends Cat {
        CometKitty(EntityType<? extends Cat> type, Level level) { super(type, level); }

        @Override public Cat getBreedOffspring(ServerLevel level, AgeableMob partner) {
            var child = (Cat) getType().create(level, EntitySpawnReason.BREEDING);
            if (child != null && isTame()) {
                child.setOwnerReference(getOwnerReference());
                child.setTame(true, true);
            }
            return child;
        }
    }

    private static final class AlienCreeper extends Creeper {
        AlienCreeper(EntityType<? extends Creeper> type, Level level) { super(type, level); }

        @Override protected void registerGoals() {
            super.registerGoals();
            goalSelector.addGoal(3, new AvoidEntityGoal<>(this, CometKitty.class, 6, 1.0, 1.2));
        }
    }

    private static final class NitroCreeper extends Creeper {
        NitroCreeper(EntityType<? extends Creeper> type, Level level) { super(type, level); }

        @Override public boolean causeFallDamage(double distance, float multiplier, net.minecraft.world.damagesource.DamageSource source) {
            if (distance > 5 && level() instanceof ServerLevel server && isAlive()) {
                server.explode(this, getX(), getY(), getZ(), isPowered() ? 20F : 3F,
                    isPowered() ? Level.ExplosionInteraction.MOB : Level.ExplosionInteraction.NONE);
                discard();
                return true;
            }
            return super.causeFallDamage(distance, multiplier, source);
        }

        @Override public void tick() {
            if (!level().isClientSide() && getTarget() != null && distanceToSqr(getTarget()) < 16 && !isIgnited()) {
                ignite();
            }
            super.tick();
        }
    }

    private static final class HeatSpider extends Spider {
        HeatSpider(EntityType<? extends Spider> type, Level level) { super(type, level); }

        @Override public boolean doHurtTarget(ServerLevel level, Entity target) {
            boolean hit = super.doHurtTarget(level, target);
            if (hit) target.igniteForSeconds(3);
            return hit;
        }

        @Override public void die(net.minecraft.world.damagesource.DamageSource source) {
            super.die(source);
            if (!(level() instanceof ServerLevel server) || !addTag("portcraft_spider_split")) {
                return;
            }
            var id = BuiltInRegistries.ENTITY_TYPE.getKey(getType());
            if (id == null || !id.getPath().equals("heatscar_spider")) return;
            var offspring = type(id.getNamespace(), "baby_heatscar_spider");
            if (offspring != null) {
                offspring.spawn(server, blockPosition().east(), EntitySpawnReason.EVENT);
                offspring.spawn(server, blockPosition().west(), EntitySpawnReason.EVENT);
            }
        }
    }

    private static final class Hellfish extends Silverfish {
        Hellfish(EntityType<? extends Silverfish> type, Level level) { super(type, level); }
    }

    private static final class Imp extends Pig {
        Imp(EntityType<? extends Pig> type, Level level) { super(type, level); }
        @Override protected void registerGoals() {
            super.registerGoals();
            goalSelector.addGoal(4, new AvoidEntityGoal<>(this, Player.class, 8, 1.0, 1.2));
        }
        @Override public Pig getBreedOffspring(ServerLevel level, AgeableMob partner) {
            return (Pig) getType().create(level, EntitySpawnReason.BREEDING);
        }
    }
}
