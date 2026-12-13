package portcraft.runtime;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.BlockColorRegistry;
import net.minecraft.client.color.block.BlockTintSource;
import java.util.List;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.animal.feline.AdultCatModel;
import net.minecraft.client.model.animal.feline.AdultFelineModel;
import net.minecraft.client.model.monster.creeper.CreeperModel;
import net.minecraft.client.renderer.entity.AgeableMobRenderer;
import net.minecraft.client.model.geom.*;
import net.minecraft.client.model.geom.builders.*;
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
                    context -> new KittyRenderer(context, skin));
                case "alien", "nitro" -> EntityRendererRegistry.register((EntityType<? extends Creeper>) view.type(),
                    context -> new CreeperRenderer(context) {
                        {
                            if (view.kind().equals("alien")) {
                                var layer = CreeperModel.createBodyLayer(CubeDeformation.NONE).apply(mesh -> {
                                    mesh.getRoot().getChild("head").addOrReplaceChild("antenna", CubeListBuilder.create()
                                        .texOffs(33,6).addBox(-0.5F,-14,-0.5F,1,6,1)
                                        .texOffs(33,1).addBox(-1,-16,-1,2,2,2), PartPose.ZERO);
                                    return mesh;
                                });
                                model = new CreeperModel(layer.bakeRoot());
                            }
                        }
                        @Override public Identifier getTextureLocation(CreeperRenderState state) { return skin; }
                    });
                case "spider", "spider_baby" -> EntityRendererRegistry.register((EntityType<? extends Spider>) view.type(),
                    context -> new SpiderRenderer<Spider>(context, ModelLayers.SPIDER) {
                        @Override protected void scale(LivingEntityRenderState state, com.mojang.blaze3d.vertex.PoseStack pose) {
                            float factor = view.kind().equals("spider_baby") ? 0.85F : 2F;
                            pose.scale(factor,factor,factor);
                        }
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

    private static final class KittyRenderer extends AgeableMobRenderer<Cat,CatRenderState,AdultCatModel> {
        final Identifier skin;
        final CatRenderer poses;
        KittyRenderer(EntityRendererProvider.Context context, Identifier skin) {
            super(context, kittyModel(false), kittyModel(true), 0.4F);
            this.skin=skin;
            poses=new CatRenderer(context);
        }
        @Override public Identifier getTextureLocation(CatRenderState state) { return skin; }
        @Override public CatRenderState createRenderState() { return new CatRenderState(); }
        @Override public void extractRenderState(Cat cat, CatRenderState state, float partial) {
            poses.extractRenderState(cat,state,partial);
        }
        private static AdultCatModel kittyModel(boolean baby) {
            var mesh=AdultFelineModel.createBodyMesh(CubeDeformation.NONE);
            mesh.getRoot().getChild("head").addOrReplaceChild("helmet", CubeListBuilder.create()
                .texOffs(34,17).addBox(-3.5F,-4,-5,7,7,8)
                .texOffs(48,12).addBox(-1,-6,-3,2,1,4)
                .texOffs(14,25).addBox(4,-2,-3,1,3,4)
                .texOffs(24,25).addBox(-5,-2,-3,1,3,4)
                .texOffs(6,29).addBox(-6,-1,-2,1,1,2)
                .texOffs(0,29).addBox(5,-1,-2,1,1,2),PartPose.ZERO);
            var layer=LayerDefinition.create(mesh,64,32);
            return new AdultCatModel((baby?layer.apply(MeshTransformer.scaling(0.5F)):layer).bakeRoot());
        }
    }

    // Natura 2.1.14 ImpModel: original box dimensions, pivots, UVs and gait.
    private static final class ImpModel extends EntityModel<LivingEntityRenderState> {
        final ModelPart rootPart;
        ImpModel(ModelPart root) { super(root); rootPart=root; }
        static ImpModel create() {
            var mesh=new MeshDefinition(); var root=mesh.getRoot();
            root.addOrReplaceChild("body", CubeListBuilder.create().texOffs(16,16).addBox(-5,0,-18.5F,10,5,9), PartPose.rotation((float)Math.PI/2,0,0));
            root.addOrReplaceChild("head", CubeListBuilder.create().texOffs(0,0).addBox(-5,-6.5F,-4,10,8,8), PartPose.offset(0,8,2));
            for(int side : new int[]{-1,1}) {
                root.addOrReplaceChild("leg"+side,CubeListBuilder.create().texOffs(0,16).addBox(-2,0,-2,4,6,4), PartPose.offset(side*3,18,2));
                root.addOrReplaceChild("arm"+side,CubeListBuilder.create().texOffs(32,0).addBox(side==1?-1.5F:-0.5F,0,1,2,5,2), PartPose.offset(side*6,10,0));
            }
            return new ImpModel(LayerDefinition.create(mesh,64,32).bakeRoot());
        }
        @Override public void setupAnim(LivingEntityRenderState state) {
            super.setupAnim(state);
            var head=rootPart.getChild("head"); head.xRot=(float)Math.toRadians(-state.xRot); head.yRot=(float)Math.toRadians(state.yRot);
            float swing=(float)Math.cos(state.walkAnimationPos*0.6662F)*1.4F*state.walkAnimationSpeed;
            for(int side:new int[]{-1,1}) {
                rootPart.getChild("arm"+side).xRot=side*swing;
                rootPart.getChild("leg"+side).xRot=-side*swing;
            }
        }
    }
    private static final class ImpRenderer extends MobRenderer<Pig, LivingEntityRenderState, ImpModel> {
        private final Identifier skin;
        ImpRenderer(EntityRendererProvider.Context context, Identifier skin) {
            super(context, ImpModel.create(), 0.4F);
            this.skin = skin;
        }
        @Override public LivingEntityRenderState createRenderState() { return new LivingEntityRenderState(); }
        @Override public Identifier getTextureLocation(LivingEntityRenderState state) { return skin; }
        @Override protected float getFlipDegrees() { return 0; }
    }
}
