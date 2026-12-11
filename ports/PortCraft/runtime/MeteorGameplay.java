package portcraft.runtime;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Fallable;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import net.minecraft.world.phys.BlockHitResult;

final class MeteorGameplay {
    private static final int SHIELD_RADIUS = 24;
    private static final long INTERVAL = 36000;
    private static final Map<String, SavedDataType<History>> HISTORY_TYPES = new ConcurrentHashMap<>();
    private static final List<String> ROCKS = List.of("fallen_meteor", "fallen_frezarite", "fallen_kreknorite", "rare_fallen_meteor");

    private MeteorGameplay() {}

    private static final class History extends SavedData {
        static final Codec<History> CODEC = RecordCodecBuilder.create(instance -> instance.group(
            Codec.LONG.optionalFieldOf("next", 0L).forGetter(value -> value.next),
            BlockPos.CODEC.optionalFieldOf("incoming").forGetter(value -> value.incoming),
            BlockPos.CODEC.optionalFieldOf("last").forGetter(value -> value.last),
            BlockPos.CODEC.listOf().optionalFieldOf("shields", List.of()).forGetter(value -> List.copyOf(value.shields))
        ).apply(instance, History::new));

        long next;
        Optional<BlockPos> incoming, last;
        final Set<BlockPos> shields;

        History() {
            this(0, Optional.empty(), Optional.empty(), List.of());
        }

        History(long next, Optional<BlockPos> incoming, Optional<BlockPos> last, List<BlockPos> shields) {
            this.next = next;
            this.incoming = incoming;
            this.last = last;
            this.shields = new HashSet<>(shields);
        }
    }

    static void install(String namespace) {
        ServerTickEvents.END_LEVEL_TICK.register(level -> {
            if (!level.dimension().equals(Level.OVERWORLD) || level.players().isEmpty() || level.getGameTime() % 20 != 0) {
                return;
            }
            var history = history(level, namespace);
            if (history.next == 0) {
                history.next = level.getGameTime() + INTERVAL;
                history.setDirty();
                return;
            }
            if (level.getGameTime() >= history.next) {
                history.next = level.getGameTime() + INTERVAL + level.getRandom().nextInt(24001);
                history.setDirty();
                var players = level.players();
                var player = players.get(level.getRandom().nextInt(players.size()));
                int east = level.getRandom().nextInt(63) - 31;
                int north = (level.getRandom().nextBoolean() ? 1 : -1) * (24 + level.getRandom().nextInt(20));
                drop(level, namespace, player.blockPosition().offset(east, 0, north), "random");
            }
        });
    }

    private static History history(ServerLevel level, String namespace) {
        var type = HISTORY_TYPES.computeIfAbsent(namespace, name -> new SavedDataType<>(
            Identifier.fromNamespaceAndPath(name, "meteor_history"), History::new, History.CODEC, null));
        return level.getDataStorage().computeIfAbsent(type);
    }

    private static boolean protectedAt(History history, BlockPos pos) {
        return history.shields.stream().anyMatch(shield -> {
            int x = shield.getX() - pos.getX();
            int z = shield.getZ() - pos.getZ();
            return Math.abs(x) <= SHIELD_RADIUS && Math.abs(z) <= SHIELD_RADIUS
                && x * x + z * z <= SHIELD_RADIUS * SHIELD_RADIUS;
        });
    }

    private static boolean drop(ServerLevel level, String namespace, BlockPos target, String type) {
        var history = history(level, namespace);
        if (protectedAt(history, target) || !level.hasChunkAt(target)) {
            return false;
        }
        String rock = switch (type) {
            case "meteorite" -> ROCKS.get(0);
            case "frezarite", "kitty" -> ROCKS.get(1);
            case "kreknorite" -> ROCKS.get(2);
            case "unknown" -> ROCKS.get(3);
            default -> ROCKS.get(level.getRandom().nextInt(3));
        };
        int surface = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, target.getX(), target.getZ());
        int height = Math.min(surface + 38, level.getMaxY() - 2);
        var sky = new BlockPos(target.getX(), height, target.getZ());
        if (!level.getBlockState(sky).isAir() || height <= surface) {
            return false;
        }
        history.incoming = Optional.of(sky);
        history.setDirty();
        var meteor = FallingBlockEntity.fall(level, sky, block(namespace, rock).defaultBlockState());
        meteor.dropItem = false;
        if (type.equals("kitty") || type.equals("unknown")) {
            meteor.addTag("portcraft_meteors_" + type);
        }
        return true;
    }

    private static Identifier id(String namespace, String path) {
        return Identifier.fromNamespaceAndPath(namespace, path);
    }

    private static Block block(String namespace, String path) {
        return BuiltInRegistries.BLOCK.getValue(id(namespace, path));
    }

    private static void reply(Player player, String message) {
        if (player instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
            serverPlayer.sendSystemMessage(Component.literal(message), true);
        }
    }

    private static void give(ServerLevel level, Player player, Item item) {
        var stack = new ItemStack(item);
        if (!player.addItem(stack)) {
            player.spawnAtLocation(level, stack);
        }
    }

    static class SlipperyStair extends StairBlock {
        SlipperyStair(BlockBehaviour.Properties properties) {
            super(Blocks.PACKED_ICE.defaultBlockState(), properties);
        }
    }

    static final class DeviceItem extends Item {
        private final String namespace, device;

        DeviceItem(Properties properties, String namespace, String device) {
            super(properties);
            this.namespace = namespace;
            this.device = device;
        }

        @Override
        public InteractionResult use(Level level, Player player, InteractionHand hand) {
            if (!(level instanceof ServerLevel server)) {
                return InteractionResult.SUCCESS;
            }
            if (device.startsWith("summoner_")) {
                var hit = player.pick(36, 1.0F, false);
                var target = hit instanceof BlockHitResult blockHit
                    ? blockHit.getBlockPos() : BlockPos.containing(hit.getLocation());
                if (server.dimension().equals(Level.OVERWORLD) &&
                    drop(server, namespace, target, device.substring("summoner_".length()))) {
                    player.getItemInHand(hand).consume(1, player);
                    reply(player, "Meteorito en camino.");
                } else {
                    reply(player, "La zona está protegida, no está cargada o no tiene cielo libre.");
                }
            } else {
                var history = history(server, namespace);
                switch (device) {
                    case "time" -> reply(player, remaining(server, history));
                    case "crash" -> reply(player, history.last.map(pos -> "Último impacto: " + pos.toShortString()).orElse("Todavía no hay impactos."));
                    case "proximity" -> reply(player, history.incoming.map(pos ->
                        "Meteorito en camino a " + Math.round(Math.sqrt(pos.distSqr(player.blockPosition()))) + " bloques.")
                        .orElse("No se detecta un meteorito en vuelo."));
                    default -> { }
                }
            }
            return InteractionResult.SUCCESS_SERVER;
        }
    }

    private static String remaining(ServerLevel level, History history) {
        long ticks = history.next == 0 ? INTERVAL : Math.max(history.next - level.getGameTime(), 0);
        return "Próxima caída natural en unos " + ticks / 20 + " segundos.";
    }

    static final class DeviceBlock extends Block {
        private final String namespace, device;

        DeviceBlock(Properties options, String namespace, String device) {
            super(options);
            this.namespace = namespace;
            this.device = device;
        }

        @Override
        protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean moved) {
            super.onPlace(state, level, pos, oldState, moved);
            if (device.equals("shield") && level instanceof ServerLevel server && !oldState.is(this)) {
                var history = history(server, namespace);
                if (history.shields.add(pos.immutable())) history.setDirty();
            }
        }

        @Override
        protected void affectNeighborsAfterRemoval(BlockState state, ServerLevel level, BlockPos pos, boolean moved) {
            super.affectNeighborsAfterRemoval(state, level, pos, moved);
            if (device.equals("shield")) {
                var history = history(level, namespace);
                if (history.shields.remove(pos)) history.setDirty();
            }
        }

        @Override
        protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
            if (level instanceof ServerLevel server) {
                var history = history(server, namespace);
                switch (device) {
                    case "timer" -> reply(player, remaining(server, history));
                    case "shield", "tester" -> reply(player, protectedAt(history, pos) ? "Zona protegida por un escudo." : "Zona sin protección.");
                    case "freezer" -> reply(player, "Usa un cubo de agua, lava, hielo o un lingote de hierro sobre el congelador.");
                    default -> { }
                }
            }
            return InteractionResult.SUCCESS;
        }

        @Override
        protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                                              InteractionHand hand, BlockHitResult hit) {
            if (!device.equals("freezer")) {
                return super.useItemOn(stack, state, level, pos, player, hand, hit);
            }
            Item product;
            boolean bucket = stack.is(Items.WATER_BUCKET) || stack.is(Items.LAVA_BUCKET);
            if (stack.is(Items.WATER_BUCKET)) product = Items.ICE;
            else if (stack.is(Items.LAVA_BUCKET)) product = Items.OBSIDIAN;
            else if (stack.is(Items.ICE)) product = Items.PACKED_ICE;
            else if (stack.is(Items.IRON_INGOT)) product = BuiltInRegistries.ITEM.getValue(id(namespace, "frozen_iron"));
            else if (stack.is(Items.PACKED_ICE)) product = BuiltInRegistries.ITEM.getValue(id(namespace, "slippery_ice_1"));
            else {
                product = null;
                for (int tier = 1; tier < 4; tier++) {
                    if (stack.is(BuiltInRegistries.ITEM.getValue(id(namespace, "slippery_ice_" + tier)))) {
                        product = BuiltInRegistries.ITEM.getValue(id(namespace, "slippery_ice_" + (tier + 1)));
                        break;
                    }
                }
                if (product == null) return super.useItemOn(stack, state, level, pos, player, hand, hit);
            }
            if (level instanceof ServerLevel server) {
                stack.consume(1, player);
                if (bucket && !player.getAbilities().instabuild) give(server, player, Items.BUCKET);
                give(server, player, product);
                level.playSound(null, pos, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 0.75F, 1);
            }
            return InteractionResult.SUCCESS;
        }
    }

    static final class MeteorRock extends Block implements Fallable {
        private final String namespace;

        MeteorRock(Properties properties, String namespace) {
            super(properties);
            this.namespace = namespace;
        }

        @Override
        public void onLand(Level level, BlockPos pos, BlockState state, BlockState replaced, FallingBlockEntity entity) {
            if (!(level instanceof ServerLevel server)) {
                return;
            }
            var history = history(server, namespace);
            history.incoming = Optional.empty();
            history.setDirty();
            if (protectedAt(history, pos)) {
                server.removeBlock(pos, false);
                return;
            }
            history.last = Optional.of(pos.immutable());
            boolean comet = entity.entityTags().contains("portcraft_meteors_kitty");
            var deposit = comet ? Blocks.PACKED_ICE.defaultBlockState() : state;
            if (comet) {
                server.setBlockAndUpdate(pos, deposit);
                var creature = PortCraftMobs.type(namespace, "comet_kitty");
                if (creature == null) creature = EntityTypes.CAT;
                var cat = creature.spawn(server, pos.above(), EntitySpawnReason.EVENT);
                if (cat != null) cat.setCustomName(Component.literal("Comet Kitty"));
            } else if (entity.entityTags().contains("portcraft_meteors_unknown")) {
                var creature = PortCraftMobs.type(namespace, "alien_creeper");
                if (creature == null) creature = EntityTypes.CREEPER;
                var creeper = creature.spawn(server, pos.above(), EntitySpawnReason.EVENT);
                if (creeper != null) creeper.setCustomName(Component.literal("Alien Creeper"));
            }
            for (int dx = -2; dx <= 2; dx++) {
                for (int dz = -2; dz <= 2; dz++) {
                    int distance = dx * dx + dz * dz;
                    var piece = pos.offset(dx, -1, dz);
                    if (distance > 5 || !server.hasChunkAt(piece) || server.getBlockEntity(piece) != null) continue;
                    var existing = server.getBlockState(piece);
                    if (existing.is(Blocks.STONE) || existing.is(Blocks.GRASS_BLOCK) || existing.is(Blocks.DIRT) ||
                        existing.is(Blocks.SAND) || existing.is(Blocks.GRAVEL) || existing.is(Blocks.SNOW_BLOCK)) {
                        server.setBlockAndUpdate(piece, deposit);
                    }
                }
            }
            server.sendParticles(ParticleTypes.LARGE_SMOKE, pos.getX() + 0.5, pos.getY() + 1, pos.getZ() + 0.5,
                32, 1, 0.8, 1, 0.04);
            server.playSound(null, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5,
                SoundEvents.GENERIC_EXPLODE, SoundSource.BLOCKS, 1.25F, 0.7F);
        }

        @Override
        public void onBrokenAfterFall(Level level, BlockPos pos, FallingBlockEntity entity) {
            if (level instanceof ServerLevel server) {
                var history = history(server, namespace);
                history.incoming = Optional.empty();
                history.setDirty();
            }
        }
    }
}
