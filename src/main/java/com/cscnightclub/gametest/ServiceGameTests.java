package com.cscnightclub.gametest;

import com.cscnightclub.Nightclub;
import com.cscnightclub.Service;
import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** The working light: one switch for the whole room, whichever switch it is. And the floors where nothing spawns in the dark. Each test has its own batch: a switch reaches 96 blocks. */
@GameTestHolder("cscnightclub")
@PrefixGameTestTemplate(false)
public final class ServiceGameTests {
    private static final String[] LAMPS = {"service_plafonnier", "service_halo"};

    /** Away from the test rooms: the beacon put under each finished test lights them up. That is in the rock, so a small room is dug around it, shut on all sides. */
    private static BlockPos dark(GameTestHelper h) {
        BlockPos p = h.absolutePos(new BlockPos(3, 60, 3));
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-4, -4, -4), p.offset(4, 4, 4))) h.getLevel().setBlock(q, Blocks.STONE.defaultBlockState(), 2);
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-3, -3, -3), p.offset(3, 3, 3))) h.getLevel().setBlock(q, Blocks.AIR.defaultBlockState(), 2);
        return p;
    }

    private static BlockState off(String id) { return Nightclub.BLOCKS.get(id).defaultBlockState(); }

    private static boolean lit(ServerLevel l, BlockPos p) {
        BlockState s = l.getBlockState(p);
        return s.getBlock() instanceof Service && s.getValue(Service.LIT);
    }

    private static void press(GameTestHelper h, BlockPos p) {
        FakePlayer who = new FakePlayer(h.getLevel(), new GameProfile(UUID.randomUUID(), "porter"));
        BlockState s = h.getLevel().getBlockState(p);
        h.assertTrue(s.use(h.getLevel(), who, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(p), Direction.NORTH, p, false)).consumesAction(), "the switch at " + p + " does nothing: " + s);
    }

    @GameTest(template = "vide", batch = "service", timeoutTicks = 20000) public static void eitherSwitchLightsTheWholeRoom(GameTestHelper h) {
        ServerLevel l = h.getLevel();
        int r = Service.REACH;
        BlockPos one = dark(h), two = one.offset(40, 3, 0);
        // near, in other chunks, and at the very edge of the reach; the last one is too far for the second switch
        List<BlockPos> near = new ArrayList<>(), all = new ArrayList<>();
        for (BlockPos d : new BlockPos[]{new BlockPos(1, 0, 1), new BlockPos(-20, 5, 30), new BlockPos(-50, 0, -50), new BlockPos(30, 20, r)}) near.add(one.offset(d));
        all.addAll(near);
        all.add(one.offset(-r, 0, 0));
        BlockPos beyond = one.offset(-r - 1, 0, 0), aside = one.offset(0, 0, -r - 1);
        l.setBlock(one, off("service_interrupteur"), 3);
        l.setBlock(two, off("service_interrupteur"), 3);
        for (int i = 0; i < all.size(); i++) l.setBlock(all.get(i), off(LAMPS[i % 2]), 3);
        for (BlockPos p : new BlockPos[]{beyond, aside}) l.setBlock(p, off("service_plafonnier"), 3);
        press(h, one);
        for (BlockPos p : all) h.assertTrue(lit(l, p) && l.getBlockState(p).getLightEmission(l, p) == 15, "still dark at " + p.subtract(one));
        h.assertTrue(lit(l, one) && lit(l, two), "the two switches do not show the same thing");
        h.assertTrue(!lit(l, beyond) && !lit(l, aside), "a lamp out of reach was lit");
        // the light itself comes from another thread, and a test server does not wait for the clock: look until it is there
        BlockPos by = all.get(0).above();
        // what is pressed next, once the light has followed: off by the second, on by the second, off by the first
        BlockPos[] next = {two, two, one};
        int[] step = {0};
        h.onEachTick(() -> {
            boolean on = step[0] % 2 == 0;
            if (step[0] > 3 || l.getBrightness(LightLayer.BLOCK, by) != (on ? 14 : 0)) return;
            if (step[0] == 3) {
                step[0]++;
                System.out.println("[SERVICE] chaque interrupteur allume et eteint tout ; lumiere pres de la lampe : 14 allumee, 0 eteinte");
                all.addAll(List.of(one, two, beyond, aside));
                for (BlockPos p : all) l.removeBlock(p, false);
                h.succeed();
                return;
            }
            press(h, next[step[0]++]);
            for (BlockPos p : near) h.assertTrue(lit(l, p) != on && l.getBlockState(p).getLightEmission(l, p) == (on ? 0 : 15), "press " + step[0] + " did not reach " + p.subtract(one));
            h.assertTrue(lit(l, one) != on && lit(l, two) != on, "the two switches do not show the same thing after press " + step[0]);
        });
    }

    /** With a short view distance the far end of the building is not even loaded: its lamps follow all the same. */
    @GameTest(template = "vide", batch = "service_loin", timeoutTicks = 1200) public static void lampsOfUnloadedChunksFollow(GameTestHelper h) {
        ServerLevel l = h.getLevel();
        BlockPos one = dark(h).offset(480, 0, 480), far = one.offset(88, 0, 88); // the land around the spawn point never unloads
        l.setBlock(one, off("service_interrupteur"), 3);
        l.setBlock(far, off("service_plafonnier"), 3);
        boolean[] done = {false};
        h.onEachTick(() -> {
            if (done[0] || l.getChunkSource().getChunkNow(far.getX() >> 4, far.getZ() >> 4) != null) return;
            done[0] = true;
            press(h, one);
            h.assertTrue(lit(l, far), "the lamp of an unloaded chunk stayed dark");
            press(h, one);
            h.assertTrue(!lit(l, far), "the lamp of an unloaded chunk stayed lit");
            System.out.println("[SERVICE] lampe d'un morceau de map decharge : allumee puis eteinte");
            l.removeBlock(far, false);
            l.removeBlock(one, false);
            h.succeed();
        });
    }

    private static BlockState whole(Block b) { return b instanceof SlabBlock ? b.defaultBlockState().setValue(SlabBlock.TYPE, SlabType.DOUBLE) : b.defaultBlockState(); }

    private static boolean spawns(ServerLevel l, BlockPos p, EntityType<?> t) { return NaturalSpawner.isSpawnPositionOk(SpawnPlacements.getPlacementType(t), l, p, t); }

    @GameTest(template = "vide", batch = "service_sol") public static void nothingSpawnsOnTheFloorsOfTheClub(GameTestHelper h) {
        ServerLevel l = h.getLevel();
        BlockPos floor = dark(h), p = floor.above();
        h.assertTrue(!Nightclub.TWINS.isEmpty(), "no floor to try");
        Nightclub.TWINS.forEach((id, from) -> {
            Block first = BuiltInRegistries.BLOCK.get(from);
            h.assertTrue(first != Blocks.AIR, id + " copies nothing: " + from);
            BlockState a = whole(Nightclub.BLOCKS.get(id)), b = whole(first);
            for (EntityType<?> t : List.of(EntityType.ZOMBIE, EntityType.SLIME, EntityType.SKELETON, EntityType.CREEPER)) {
                l.setBlock(floor, b, 3);
                h.assertTrue(l.getBrightness(LightLayer.BLOCK, p) == 0, "the trial is not in the dark: " + l.getBrightness(LightLayer.BLOCK, p));
                h.assertTrue(spawns(l, p, t), t + " should spawn on " + from + ": the trial proves nothing (" + l.getBlockState(floor) + ", floor " + l.getBlockState(floor).isValidSpawn(l, floor, t) + ", border " + l.getWorldBorder().isWithinBounds(p) + " " + l.getWorldBorder().getSize() + ", " + SpawnPlacements.getPlacementType(t) + ", " + l.getBlockState(p) + ", " + l.getBlockState(p.above()) + ")");
                l.setBlock(floor, a, 3);
                h.assertTrue(!spawns(l, p, t), t + " spawns on " + id);
            }
            h.assertTrue(a.getSoundType() == b.getSoundType() && a.getDestroySpeed(l, floor) == b.getDestroySpeed(l, floor) && a.isSolidRender(l, floor) && a.getLightEmission(l, floor) == b.getLightEmission(l, floor), id + " is not the twin of " + from);
        });
        // nor on anything else of the club: furniture, steelwork, brass
        Nightclub.BLOCKS.forEach((id, b) -> {
            for (BlockState s : b.getStateDefinition().getPossibleStates()) h.assertTrue(!s.isValidSpawn(l, floor, EntityType.ZOMBIE) && !s.isValidSpawn(l, floor, EntityType.SLIME), "a monster spawns on " + s);
        });
        l.removeBlock(floor, false);
        System.out.println("[SERVICE] sols sans monstre : " + Nightclub.TWINS);
        h.succeed();
    }

    @GameTest(template = "vide", batch = "service_etats") public static void serviceBlocksAreLight(GameTestHelper h) {
        BlockPos a = h.absolutePos(new BlockPos(3, 2, 3));
        int[] n = {0};
        Nightclub.BLOCKS.forEach((id, b) -> {
            if (!(b instanceof Service)) return;
            n[0]++;
            h.assertTrue(!b.defaultBlockState().getValue(Service.LIT), id + " comes lit");
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                h.assertTrue(!s.hasBlockEntity() && !s.isSolidRender(h.getLevel(), a) && s.getCollisionShape(h.getLevel(), a).isEmpty(), id + " is in the way: " + s);
                h.assertTrue(s.getShape(h.getLevel(), a).isEmpty() == id.equals("service_halo"), id + ": wrong outline");
                h.assertTrue(s.getLightEmission(h.getLevel(), a) == (s.getValue(Service.LIT) && !id.equals("service_interrupteur") ? 15 : 0), id + ": wrong light: " + s);
            }
        });
        h.assertTrue(n[0] == 3 && Nightclub.BLOCKS.get("service_halo").defaultBlockState().canBeReplaced(), n[0] + " service blocks");
        h.assertTrue(Nightclub.BLOCKS.containsKey("balise_sol") && Nightclub.BLOCKS.get("balise_sol").defaultBlockState().getLightEmission(h.getLevel(), a) == 2, "balise_sol should give 2");
        h.succeed();
    }
}
