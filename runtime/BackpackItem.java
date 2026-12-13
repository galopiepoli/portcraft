package portcraft.runtime;

import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.Level;

final class BackpackItem extends Item {
    final int capacity;
    BackpackItem(Properties props, int capacity) {
        super(props.stacksTo(1).component(DataComponents.CONTAINER, ItemContainerContents.EMPTY));
        this.capacity = capacity;
    }
    @Override public boolean canFitInsideContainerItems() { return false; }
    @Override public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if (!(player instanceof ServerPlayer server)) return InteractionResult.SUCCESS;
        ItemStack bag = player.getItemInHand(hand);
        var legacy = bag.get(DataComponents.BUNDLE_CONTENTS);
        int size = Math.max(capacity, legacy == null ? 0 : legacy.size());
        var saved = bag.getOrDefault(DataComponents.CONTAINER, ItemContainerContents.EMPTY);
        size = Math.max(size, saved.size());
        var contents = NonNullList.withSize(size, ItemStack.EMPTY);
        saved.copyInto(contents);
        if (legacy != null && saved.equals(ItemContainerContents.EMPTY)) {
            var old = legacy.itemCopies().toList();
            for (int i=0;i<old.size();i++) contents.set(i,old.get(i));
            bag.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(contents));
            bag.remove(DataComponents.BUNDLE_CONTENTS);
        }
        int start = size > 54 && player.isShiftKeyDown() ? 54 : 0;
        int usable = Math.min(54,size-start), rows = (usable+8)/9;
        var page = new SimpleContainer(rows*9) {
            @Override public void setChanged() {
                for (int i=0;i<usable;i++) contents.set(start+i,getItem(i));
                bag.set(DataComponents.CONTAINER, ItemContainerContents.fromItems(contents));
            }
            @Override public boolean stillValid(Player p) { return p.getItemInHand(hand)==bag; }
        };
        for(int i=0;i<usable;i++) page.getItems().set(i,contents.get(start+i));
        var types = java.util.List.of(MenuType.GENERIC_9x1,MenuType.GENERIC_9x2,MenuType.GENERIC_9x3,MenuType.GENERIC_9x4,MenuType.GENERIC_9x5,MenuType.GENERIC_9x6);
        server.openMenu(new SimpleMenuProvider((id,inv,p)->new ChestMenu(types.get(rows-1),id,inv,page,rows) {
            @Override protected Slot addSlot(Slot slot) {
                if(slot.container != page) return super.addSlot(slot);
                int i=slot.getContainerSlot();
                return super.addSlot(new Slot(page,i,slot.x,slot.y) {
                    @Override public boolean mayPlace(ItemStack s) { return i<usable && s.getItem().canFitInsideContainerItems(); }
                });
            }
            @Override public void clicked(int slot,int button,ContainerInput input,Player p) {
                if(input==ContainerInput.SWAP || (slot>=0 && slot<slots.size() && getSlot(slot).getItem()==bag)) return;
                super.clicked(slot,button,input,p);
            }
        },bag.getHoverName()));
        return InteractionResult.SUCCESS;
    }
}
