package portcraft.runtime;

import com.google.gson.JsonObject;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.NonNullList;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.PressurePlateBlock;
import net.minecraft.world.level.block.RedstoneLampBlock;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.HopperBlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;

final class ClassicBlocks {
    private static final Set<Block> CONTAINERS = new HashSet<>();
    private static BlockEntityType<Storage> storageType;

    private ClassicBlocks() {}

    static Block create(String behavior, String namespace, BlockBehaviour.Properties options, JsonObject definition) {
        return switch (behavior) {
            case "storage", "duct" -> {
                var block = new StorageBlock(options, definition.get("classic_slots").getAsInt(), behavior.equals("duct"));
                CONTAINERS.add(block);
                yield block;
            }
            case "player_plate" -> new PlayerPlate(options.noOcclusion());
            case "colored_lamp" -> new RedstoneLampBlock(options.lightLevel(state ->
                state.getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.LIT) ? 15 : 0));
            case "camouflage" -> new Camouflage(options);
            case "drawbridge" -> new Drawbridge(options, namespace);
            case "cloud" -> new Cloud(options);
            case "rope_board" -> new RopeBoard(options.noOcclusion());
            case "infested_ore" -> new InfestedOre(options, namespace);
            default -> throw new IllegalArgumentException("Comportamiento de bloque desconocido: " + behavior);
        };
    }

    static void finishRegistration() {
        if (!CONTAINERS.isEmpty()) {
            storageType = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE,
                Identifier.parse("portcraft_runtime:classic_storage"), new BlockEntityType<>(Storage::new, Set.copyOf(CONTAINERS)));
        }
    }

    private static final class StorageBlock extends BaseEntityBlock {
        final int slots;
        final boolean duct;

        StorageBlock(Properties options, int slots, boolean duct) {
            super(options);
            this.slots = slots;
            this.duct = duct;
        }


        @Override public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
            return new Storage(pos, state);
        }

        @Override
        protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
            if (!level.isClientSide() && level.getBlockEntity(pos) instanceof Storage storage) {
                storage.open(player);
            }
            return InteractionResult.SUCCESS;
        }

        @Override
        public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
            return !duct || level.isClientSide() ? null : createTickerHelper(type, storageType, Storage::transfer);
        }
    }

    private static final class Storage extends BaseContainerBlockEntity {
        private NonNullList<ItemStack> items;

        Storage(BlockPos pos, BlockState state) {
            super(storageType, pos, state);
            items = NonNullList.withSize(((StorageBlock) state.getBlock()).slots, ItemStack.EMPTY);
        }

        @Override protected Component getDefaultName() { return getBlockState().getBlock().getName(); }
        @Override public int getContainerSize() { return items.size(); }
        @Override protected NonNullList<ItemStack> getItems() { return items; }
        @Override protected void setItems(NonNullList<ItemStack> entries) { items = entries; }

        void open(Player player) {
            if (items.size() <= 54 || !player.isShiftKeyDown()) {
                player.openMenu(this);
                return;
            }
            player.openMenu(new SimpleMenuProvider(
                (id, inventory, owner) -> menu(id, inventory, new Page(this, 54, items.size() - 54)),
                getDisplayName().copy().append(" [2]")));
        }

        @Override protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
            return menu(id, inventory, items.size() <= 54 ? this : new Page(this, 0, 54));
        }

        private static AbstractContainerMenu menu(int id, Inventory inventory, Container view) {
            int rows = view.getContainerSize() / 9;
            var type = switch (rows) {
                case 1 -> MenuType.GENERIC_9x1;
                case 2 -> MenuType.GENERIC_9x2;
                case 3 -> MenuType.GENERIC_9x3;
                case 4 -> MenuType.GENERIC_9x4;
                case 5 -> MenuType.GENERIC_9x5;
                case 6 -> MenuType.GENERIC_9x6;
                default -> throw new IllegalStateException("Filas de contenedor no válidas");
            };
            return new ChestMenu(type, id, inventory, view, rows);
        }

        @Override protected void loadAdditional(ValueInput input) {
            super.loadAdditional(input);
            ContainerHelper.loadAllItems(input, items);
        }

        @Override protected void saveAdditional(ValueOutput output) {
            super.saveAdditional(output);
            ContainerHelper.saveAllItems(output, items);
        }

        @Override public void preRemoveSideEffects(BlockPos pos, BlockState state) {
            if (getLevel() instanceof ServerLevel level) {
                Containers.dropContents(level, pos, this);
                clearContent();
            }
            super.preRemoveSideEffects(pos, state);
        }

        static void transfer(Level level, BlockPos pos, BlockState state, Storage storage) {
            if (level.getGameTime() % 8 != 0 || level.hasNeighborSignal(pos)) return;
            var neighbor = HopperBlockEntity.getContainerAt(level, pos.below());
            if (neighbor == null) return;
            for (int slot = 0; slot < storage.getContainerSize(); slot++) {
                var stack = storage.getItem(slot);
                if (!stack.isEmpty() && HopperBlockEntity.addItem(storage, neighbor, stack.copyWithCount(1), Direction.UP).isEmpty()) {
                    storage.removeItem(slot, 1);
                    storage.setChanged();
                    return;
                }
            }
        }
    }

    private record Page(Storage storage, int offset, int size) implements Container {
        @Override public int getContainerSize() { return size; }
        @Override public boolean isEmpty() {
            for (int slot = 0; slot < size; slot++) if (!getItem(slot).isEmpty()) return false;
            return true;
        }
        @Override public ItemStack getItem(int slot) { return storage.getItem(offset + slot); }
        @Override public ItemStack removeItem(int slot, int number) { return storage.removeItem(offset + slot, number); }
        @Override public ItemStack removeItemNoUpdate(int slot) { return storage.removeItemNoUpdate(offset + slot); }
        @Override public void setItem(int slot, ItemStack item) { storage.setItem(offset + slot, item); }
        @Override public void setChanged() { storage.setChanged(); }
        @Override public boolean stillValid(Player player) { return storage.stillValid(player); }
        @Override public void clearContent() {
            for (int slot = 0; slot < size; slot++) setItem(slot, ItemStack.EMPTY);
        }
    }

    private static final class RopeBoard extends Block {
        private static final VoxelShape SHAPE = box(0, 0, 0, 16, 4, 16);

        RopeBoard(Properties options) { super(options); }
        @Override protected VoxelShape getShape(BlockState state, BlockGetter world, BlockPos pos, CollisionContext context) {
            return SHAPE;
        }
        @Override protected VoxelShape getCollisionShape(BlockState state, BlockGetter world, BlockPos pos, CollisionContext context) {
            return SHAPE;
        }
    }

    private static final class InfestedOre extends Block {
        private final String namespace;
        InfestedOre(Properties options, String namespace) {
            super(options);
            this.namespace = namespace;
        }
        @Override public void playerDestroy(ServerLevel level, net.minecraft.server.level.ServerPlayer player,
            BlockPos pos, BlockState state, BlockEntity entity, ItemStack tool) {
            super.playerDestroy(level, player, pos, state, entity, tool);
            PortCraftMobs.type(namespace, "hellfish").spawn(level, pos, net.minecraft.world.entity.EntitySpawnReason.TRIGGERED);
        }
    }

    private static final class PlayerPlate extends PressurePlateBlock {
        PlayerPlate(Properties options) { super(BlockSetType.IRON, options); }

        @Override protected int getSignalStrength(Level level, BlockPos pos) {
            var bounds = new AABB(pos).deflate(0.061, 0, 0.061);
            return level.getEntitiesOfClass(Player.class, bounds, player -> !player.isSpectator()).isEmpty() ? 0 : 15;
        }
    }

    private static final class Cloud extends Block {
        Cloud(Properties options) { super(options); }
        @Override public void fallOn(Level level, BlockState state, BlockPos pos, Entity entity, double distance) {}
    }

    private static final class Camouflage extends Block {
        private static final IntegerProperty COVER = IntegerProperty.create("cover", 0, 4);

        Camouflage(Properties options) {
            super(options);
            registerDefaultState(defaultBlockState().setValue(COVER, 0));
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            builder.add(COVER);
        }

        @Override
        protected InteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                                              InteractionHand hand, BlockHitResult hit) {
            int cover = stack.is(Items.OAK_PLANKS) ? 1 : stack.is(Items.COBBLESTONE) ? 2
                : stack.is(Items.STONE_BRICKS) ? 3 : stack.is(Items.IRON_BLOCK) ? 4 : 0;
            if (cover == 0 || state.getValue(COVER) == cover) return super.useItemOn(stack, state, level, pos, player, hand, hit);
            if (!level.isClientSide()) {
                level.setBlockAndUpdate(pos, state.setValue(COVER, cover));
                stack.consume(1, player);
            }
            return InteractionResult.SUCCESS;
        }
    }

    private static final class Drawbridge extends Block {
        private final String namespace;

        Drawbridge(Properties options, String namespace) {
            super(options);
            this.namespace = namespace;
        }

        @Override protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block source, Orientation orientation, boolean moved) {
            if (level instanceof ServerLevel server) server.scheduleTick(pos, this, 1);
        }

        @Override protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
            var segment = BuiltInRegistries.BLOCK.getValue(Identifier.fromNamespaceAndPath(namespace, "bridge_segment"));
            boolean powered = level.hasNeighborSignal(pos);
            for (int i = 1; i <= 4; i++) {
                var target = pos.relative(Direction.EAST, i);
                if (!level.hasChunkAt(target)) break;
                var existing = level.getBlockState(target);
                if (powered && existing.isAir()) level.setBlockAndUpdate(target, segment.defaultBlockState());
                else if (!powered && existing.is(segment)) level.removeBlock(target, false);
                else if (!existing.is(segment) && !existing.isAir()) break;
            }
        }
    }
}
