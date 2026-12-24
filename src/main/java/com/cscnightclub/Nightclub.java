package com.cscnightclub;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.Reader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegisterEvent;

/** The furniture and the steelwork of the nightclub. Plain blocks, all of them part of the chunk; the lists come from tools/genere.py. */
@Mod(Nightclub.MOD_ID)
public final class Nightclub {
    public static final String MOD_ID = "cscnightclub";
    public static final Map<String, Block> BLOCKS = new LinkedHashMap<>();
    public static final Map<String, Item> ITEMS = new LinkedHashMap<>();
    public static final Map<String, Ensemble> ENSEMBLES = new LinkedHashMap<>();
    /** The floors nothing spawns on, and the vanilla block each one copies. */
    public static final Map<String, ResourceLocation> TWINS = new LinkedHashMap<>();
    private static final Map<String, Boolean> HELP = new LinkedHashMap<>();

    public Nightclub() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener(Nightclub::register);
    }

    private static void register(RegisterEvent e) {
        if (BLOCKS.isEmpty()) {
            read("blocs", Nightclub::block);
            read("ensembles", Nightclub::ensemble);
        }
        BLOCKS.forEach((id, b) -> e.register(ForgeRegistries.Keys.BLOCKS, new ResourceLocation(MOD_ID, id), () -> b));
        if (e.getRegistryKey().equals(ForgeRegistries.Keys.ITEMS)) {
            BLOCKS.forEach((id, b) -> {
                if (!(b instanceof PartBlock)) ITEMS.put(id, new BlockItem(b, new Item.Properties()));
            });
            ENSEMBLES.forEach((id, s) -> ITEMS.put(id, s.item = new EnsembleItem(s, HELP.get(id))));
        }
        ITEMS.forEach((id, i) -> e.register(ForgeRegistries.Keys.ITEMS, new ResourceLocation(MOD_ID, id), () -> i));
        e.register(Registries.CREATIVE_MODE_TAB, h -> h.register(ResourceKey.create(Registries.CREATIVE_MODE_TAB, new ResourceLocation(MOD_ID, "nightclub")),
            CreativeModeTab.builder().title(Component.translatable("itemGroup.cscnightclub")).icon(() -> new ItemStack(ITEMS.get("portique_f1"))).displayItems((p, out) -> ITEMS.values().forEach(out::accept)).build()));
    }

    private static BlockBehaviour.Properties look(JsonObject d) {
        SoundType sound = switch (d.get("son").getAsString()) {
            case "metal" -> SoundType.METAL;
            case "glass" -> SoundType.GLASS;
            case "stone" -> SoundType.STONE;
            case "wool" -> SoundType.WOOL;
            default -> SoundType.WOOD;
        };
        int light = d.has("lumiere") ? d.get("lumiere").getAsInt() : 0;
        return BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BLACK).strength(1.5F, 3).sound(sound).noOcclusion().lightLevel(s -> light).isValidSpawn((s, l, p, t) -> false);
    }

    private static void block(JsonObject d) {
        String id = d.get("id").getAsString();
        String sort = d.has("service") ? d.get("service").getAsString() : d.has("jumeau") ? "sol" : d.has("plein") ? "plein" : "";
        double[][] boxes = boxes(d.getAsJsonArray("boites"));
        switch (sort) {
            case "" -> {
                BlockBehaviour.Properties p = look(d);
                if (d.get("traversable").getAsBoolean()) p.noCollission();
                BLOCKS.put(id, DecorBlock.make(p.forceSolidOn(), d.has("kinds") ? d.get("kinds").getAsInt() : 0, d.has("rang"), d.has("cadre"), boxes));
            }
            // a real full cube, or its slab: it hides its neighbours and stops the sound like any wall. A floor is the vanilla block it copies in everything but one: nothing spawns on it
            case "plein", "sol" -> {
                BlockBehaviour.Properties p = BlockBehaviour.Properties.of().mapColor(MapColor.COLOR_BROWN).strength(1.5F, 3).sound(SoundType.METAL);
                if (sort.equals("sol")) {
                    ResourceLocation from = new ResourceLocation(d.get("jumeau").getAsString());
                    TWINS.put(id, from);
                    p = BlockBehaviour.Properties.copy(BuiltInRegistries.BLOCK.get(from));
                }
                p.isValidSpawn((s, l, at, t) -> false);
                BLOCKS.put(id, d.get("plein").getAsString().equals("dalle") ? new net.minecraft.world.level.block.SlabBlock(p) : new Block(p));
            }
            default -> {
                int light = d.get("lumiere").getAsInt();
                BlockBehaviour.Properties p = look(d).noCollission().pushReaction(PushReaction.DESTROY).lightLevel(s -> s.getValue(Service.LIT) ? light : 0);
                BLOCKS.put(id, switch (sort) {
                    case "plafonnier" -> new Service.Strip(p, boxes);
                    case "halo" -> new Service.Halo(p.replaceable().noParticlesOnBreak());
                    case "interrupteur" -> new Service.Switch(p, boxes);
                    default -> throw new IllegalStateException(d.toString());
                });
            }
        }
    }

    private static void ensemble(JsonObject d) {
        String id = d.get("id").getAsString();
        Ensemble e = new Ensemble(id, Ensemble.Mode.valueOf(d.get("pose").getAsString().toUpperCase(Locale.ROOT)), d.get("diagonale").getAsBoolean(), d.get("suite").isJsonNull() ? null : d.get("suite").getAsString());
        for (JsonElement w : d.getAsJsonArray("murs")) {
            JsonArray a = w.getAsJsonArray();
            e.walls.add(new Ensemble.Wall(new BlockPos(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()), Direction.byName(a.get(3).getAsString())));
        }
        for (JsonElement x : d.getAsJsonArray("blocs")) {
            JsonObject b = x.getAsJsonObject();
            List<BlockPos> at = new ArrayList<>();
            List<double[][]> boxes = new ArrayList<>();
            boolean[] open = new boolean[b.getAsJsonArray("cases").size()];
            for (JsonElement y : b.getAsJsonArray("cases")) {
                JsonObject c = y.getAsJsonObject();
                at.add(new BlockPos(c.get("x").getAsInt(), c.get("y").getAsInt(), c.get("z").getAsInt()));
                open[boxes.size()] = c.has("libre");
                boxes.add(boxes(c.getAsJsonArray("boites")));
            }
            int kinds = b.get("kinds").getAsInt();
            PartBlock block = PartBlock.make(look(d).pushReaction(PushReaction.BLOCK).forceSolidOn(), e, kinds, at, boxes, open);
            BLOCKS.put(b.get("id").getAsString(), block);
            e.kinds = Math.max(e.kinds, kinds);
            for (int i = 0; i < at.size(); i++) {
                e.cells.add(new Ensemble.Cell(at.get(i), block, i));
                e.height = Math.max(e.height, at.get(i).getY() + 1);
            }
        }
        ENSEMBLES.put(id, e);
        HELP.put(id, d.get("aide").getAsBoolean());
    }

    private static double[][] boxes(JsonArray l) {
        double[][] out = new double[l.size()][6];
        for (int i = 0; i < out.length; i++) for (int k = 0; k < 6; k++) out[i][k] = l.get(i).getAsJsonArray().get(k).getAsDouble();
        return out;
    }

    private static void read(String list, java.util.function.Consumer<JsonObject> each) {
        try (Reader in = new InputStreamReader(Nightclub.class.getResourceAsStream("/cscnightclub_" + list + ".json"), StandardCharsets.UTF_8)) {
            for (JsonElement e : JsonParser.parseReader(in).getAsJsonArray()) each.accept(e.getAsJsonObject());
        } catch (IOException x) {
            throw new UncheckedIOException(x);
        }
    }
}
