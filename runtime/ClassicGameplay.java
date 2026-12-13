package portcraft.runtime;

import com.google.gson.JsonObject;
import java.util.ArrayDeque;
import java.util.HashSet;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BundleItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.BundleContents;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.GenerationStep;

final class ClassicGameplay {
    private static final ThreadLocal<Boolean> CHAINING = ThreadLocal.withInitial(() -> false);
    private static final TagKey<net.minecraft.world.level.block.Block> ORES =
        TagKey.create(Registries.BLOCK, Identifier.parse("c:ores"));

    private ClassicGameplay() {}

    static Item createItem(String namespace, String path, String behavior, Item.Properties props) {
        return switch (behavior) {
            case "backpack" -> new BackpackItem(props, switch(path) { case "basic_backpack" -> 18; case "iron_backpack" -> 36; case "gold_backpack" -> 54; case "diamond_backpack" -> 77; default -> 27; });
            case "rope_bridge" -> new RopeBridge(props, namespace);
            default -> throw new IllegalArgumentException("Comportamiento de objeto desconocido: " + behavior);
        };
    }

    static void install(String namespace, JsonObject profile) {
        for (var value : profile.getAsJsonArray("features")) {
            switch (value.getAsString()) {
                case "treecapitator" -> installMining(true);
                case "veinminer" -> installMining(false);
                case "stackie" -> ServerTickEvents.END_LEVEL_TICK.register(ClassicGameplay::tickStacking);
                default -> throw new IllegalArgumentException("Función clásica desconocida: " + value);
            }
        }
        for (var value : profile.getAsJsonArray("ores")) {
            var ore = value.getAsJsonObject();
            BiomeModifications.addFeature(
                ore.get("nether").getAsBoolean() ? BiomeSelectors.foundInTheNether() : BiomeSelectors.foundInOverworld(),
                GenerationStep.Decoration.UNDERGROUND_ORES,
                ResourceKey.create(Registries.PLACED_FEATURE,
                    Identifier.fromNamespaceAndPath(namespace, ore.get("id").getAsString())));
        }
    }

    private static void installMining(boolean trees) {
        PlayerBlockBreakEvents.AFTER.register((world, player, pos, original, blockEntity) -> {
            if (!(world instanceof ServerLevel level) || !(player instanceof ServerPlayer serverPlayer)
                || CHAINING.get() || serverPlayer.gameMode.getGameModeForPlayer() == net.minecraft.world.level.GameType.CREATIVE || player.isSpectator()) return;
            var tool = player.getMainHandItem();
            if (trees) {
                if (!original.is(BlockTags.LOGS) || !tool.is(ItemTags.AXES)) return;
            } else if (!player.isShiftKeyDown() || !original.is(ORES) || !tool.is(ItemTags.PICKAXES)) {
                return;
            }
            chain(level, serverPlayer, pos, original, trees);
        });
    }

    private static void chain(ServerLevel level, ServerPlayer player, BlockPos origin, BlockState original, boolean trees) {
        var visited = new HashSet<BlockPos>();
        var queue = new ArrayDeque<BlockPos>();
        queue.add(origin);
        visited.add(origin);
        int remaining = trees ? 48 : 32;
        CHAINING.set(true);
        try {
            while (!queue.isEmpty() && remaining > 0 && !player.getMainHandItem().isEmpty()) {
                var pos = queue.removeFirst();
                for (var direction : Direction.values()) {
                    var target = pos.relative(direction);
                    if (remaining == 0 || player.getMainHandItem().isEmpty()) break;
                    if (trees && target.getY() < origin.getY() || target.distManhattan(origin) > 16
                        || !visited.add(target) || !level.hasChunkAt(target)) continue;
                    var state = level.getBlockState(target);
                    if (!state.is(original.getBlock()) || level.getBlockEntity(target) != null) continue;
                    if (player.gameMode.destroyBlock(target)) {
                        remaining--;
                        queue.addLast(target);
                    }
                }
            }
        } finally {
            CHAINING.remove();
        }
    }

    private static void tickStacking(ServerLevel level) {
        if (level.getGameTime() % 20 != 0) return;
        var checked = new HashSet<Integer>();
        for (var player : level.players()) {
            var items = level.getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(12),
                item -> item.getOwner() == null && !item.hasPickUpDelay() && !item.getItem().isEmpty());
            int limit = Math.min(items.size(), 120);
            for (int i = 0; i < limit; i++) {
                var target = items.get(i);
                if (!target.isAlive() || !checked.add(target.getId())) continue;
                var stack = target.getItem();
                for (int j = i + 1; j < limit && stack.getCount() < stack.getMaxStackSize(); j++) {
                    var source = items.get(j);
                    if (!source.isAlive() || target.distanceToSqr(source) > 9) continue;
                    if (!ItemStack.isSameItemSameComponents(stack, source.getItem())) continue;
                    stack = ItemEntity.merge(stack, source.getItem(), stack.getMaxStackSize());
                    target.setItem(stack);
                    if (source.getItem().isEmpty()) source.discard();
                }
            }
        }
    }

    private static final class RopeBridge extends Item {
        private final String namespace;

        RopeBridge(Properties props, String namespace) {
            super(props);
            this.namespace = namespace;
        }

        @Override public InteractionResult use(Level level, Player player, InteractionHand hand) {
            if (!(level instanceof ServerLevel server)) return InteractionResult.SUCCESS;
            var start = player.blockPosition().below();
            var direction = player.getDirection();
            int gap = 0;
            for (int i = 1; i <= 12; i++) {
                var pos = start.relative(direction, i);
                if (!server.hasChunkAt(pos) || server.getBlockEntity(pos) != null) return InteractionResult.FAIL;
                if (!server.isEmptyBlock(pos)) break;
                if (!server.mayInteract(player, pos)) return InteractionResult.FAIL;
                gap++;
            }
            if (gap == 0 || gap == 12) return InteractionResult.PASS;
            var planks = Items.OAK_PLANKS;
            if (!player.getAbilities().instabuild && player.getInventory().countItem(planks) < gap) {
                if (player instanceof ServerPlayer user)
                    user.sendSystemMessage(Component.literal("La pasarela necesita " + gap + " tablones de roble."), true);
                return InteractionResult.FAIL;
            }
            if (!player.getAbilities().instabuild) {
                int remaining = gap;
                for (int slot = 0; slot < player.getInventory().getContainerSize() && remaining > 0; slot++) {
                    if (player.getInventory().getItem(slot).is(planks))
                        remaining -= player.getInventory().removeItem(slot, remaining).getCount();
                }
            }
            var board = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getValue(
                Identifier.fromNamespaceAndPath(namespace, "bridge_board"));
            if (board == Blocks.AIR) board = Blocks.OAK_SLAB;
            for (int i = 1; i <= gap; i++)
                server.setBlockAndUpdate(start.relative(direction, i), board.defaultBlockState());
            return InteractionResult.SUCCESS_SERVER;
        }
    }
}
