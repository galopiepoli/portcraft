package portcraft.runtime;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.BlockColorRegistry;
import net.minecraft.client.color.block.BlockTintSource;
import java.util.List;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.CatRenderer;
import net.minecraft.client.renderer.entity.CreeperRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.SilverfishRenderer;
import net.minecraft.client.renderer.entity.SpiderRenderer;
import net.minecraft.client.renderer.entity.state.CatRenderState;
import net.minecraft.client.renderer.entity.state.CreeperRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.feline.Cat;
import net.minecraft.world.entity.animal.pig.Pig;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.monster.spider.Spider;

public final class PortCraftClient implements ClientModInitializer {
    @Override @SuppressWarnings("unchecked")
    public void onInitializeClient() {
        PortCraftRuntime.BLOCK_TINTS.forEach((block, tint) ->
            BlockColorRegistry.register(List.<BlockTintSource>of(state -> 0xff000000 | tint), block));
        for (var view : PortCraftMobs.VISUALS) {
            var skin = view.skin();
            switch (view.kind()) {
                case "kitten" -> EntityRendererRegistry.register((EntityType<? extends Cat>) view.type(),
                    context -> new CatRenderer(context) {
                        @Override public Identifier getTextureLocation(CatRenderState state) { return skin; }
                    });
                case "alien", "nitro" -> EntityRendererRegistry.register((EntityType<? extends Creeper>) view.type(),
                    context -> new CreeperRenderer(context) {
                        @Override public Identifier getTextureLocation(CreeperRenderState state) { return skin; }
                    });
                case "spider", "spider_baby" -> EntityRendererRegistry.register((EntityType<? extends Spider>) view.type(),
                    context -> new SpiderRenderer<Spider>(context, view.kind().equals("spider_baby")
                        ? ModelLayers.CAVE_SPIDER : ModelLayers.SPIDER) {
                        @Override public Identifier getTextureLocation(LivingEntityRenderState state) { return skin; }
                    });
                case "hellfish" -> EntityRendererRegistry.register((EntityType<? extends Silverfish>) view.type(),
                    context -> new SilverfishRenderer(context) {
                        @Override public Identifier getTextureLocation(LivingEntityRenderState state) { return skin; }
                    });
                case "imp" -> EntityRendererRegistry.register((EntityType<? extends Pig>) view.type(),
                    context -> new ImpRenderer(context, skin));
                default -> throw new IllegalArgumentException("Tipo visual desconocido: " + view.kind());
            }
        }
    }

    private static final class ImpRenderer extends MobRenderer<Pig, HumanoidRenderState, HumanoidModel<HumanoidRenderState>> {
        private final Identifier skin;
        ImpRenderer(EntityRendererProvider.Context context, Identifier skin) {
            super(context, new HumanoidModel<>(context.bakeLayer(ModelLayers.ZOMBIE)), 0.4F);
            this.skin = skin;
        }
        @Override public HumanoidRenderState createRenderState() { return new HumanoidRenderState(); }
        @Override public Identifier getTextureLocation(HumanoidRenderState state) { return skin; }
        @Override protected float getFlipDegrees() { return 0; }
    }
}
