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

    private static BlockState whole(Block b) { return b instanceof SlabBlock ? b.defaultBlockState().setValue(SlabBlock.TYPE, SlabType.DOUBLE) : b.defaultBlockState(); }

    private static boolean spawns(ServerLevel l, BlockPos p, EntityType<?> t) { return NaturalSpawner.isSpawnPositionOk(SpawnPlacements.getPlacementType(t), l, p, t); }
}
