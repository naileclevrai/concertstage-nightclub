package com.cscnightclub;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** The working light of the room: lamps, and switches that turn all of them on or off at once. No address, no data, and nothing runs between two clicks. */
public abstract class Service extends Block {
    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    /** How far a switch reaches, along each axis. */
    public static final int REACH = 96;

    private Service(Properties p) { super(p); }

    /** Every service block in reach of {@code at} takes this state, the other switches too. Gives how many changed. */
    public static int set(ServerLevel l, BlockPos at, boolean lit) {
        int changed = 0;
        for (int cx = SectionPos.blockToSectionCoord(at.getX() - REACH); cx <= SectionPos.blockToSectionCoord(at.getX() + REACH); cx++)
            for (int cz = SectionPos.blockToSectionCoord(at.getZ() - REACH); cz <= SectionPos.blockToSectionCoord(at.getZ() + REACH); cz++) {
                LevelChunk chunk = existing(l, cx, cz);
                if (chunk == null) continue;
                LevelChunkSection[] sections = chunk.getSections();
                for (int i = 0; i < sections.length; i++) {
                    int y0 = SectionPos.sectionToBlockCoord(chunk.getSectionYFromSectionIndex(i));
                    if (y0 > at.getY() + REACH || y0 + 15 < at.getY() - REACH || sections[i].hasOnlyAir() || !sections[i].maybeHas(s -> s.getBlock() instanceof Service)) continue;
                    for (int k = 0; k < 4096; k++) {
                        BlockState s = sections[i].getBlockState(k & 15, k >> 8, k >> 4 & 15);
                        if (!(s.getBlock() instanceof Service) || s.getValue(LIT) == lit) continue;
                        BlockPos p = new BlockPos(SectionPos.sectionToBlockCoord(cx) + (k & 15), y0 + (k >> 8), SectionPos.sectionToBlockCoord(cz) + (k >> 4 & 15));
                        if (Math.abs(p.getX() - at.getX()) > REACH || Math.abs(p.getY() - at.getY()) > REACH || Math.abs(p.getZ() - at.getZ()) > REACH) continue;
                        // told to the players, without waking the neighbours
                        if (l.setBlock(p, s.setValue(LIT, lit), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE)) changed++;
                    }
                }
            }
        return changed;
    }

    /** The chunk, read from the disk if it has to be, but never generated. */
    private static LevelChunk existing(ServerLevel l, int x, int z) {
        LevelChunk now = l.getChunkSource().getChunkNow(x, z);
        if (now != null) return now;
        var stored = l.getChunkSource().getChunk(x, z, ChunkStatus.EMPTY, true);
        return stored == null || !stored.getStatus().isOrAfter(ChunkStatus.FULL) ? null : l.getChunk(x, z);
    }

    /** A thin strip under a ceiling. */
    public static final class Strip extends Service {
        public static final EnumProperty<Direction.Axis> AXIS = BlockStateProperties.HORIZONTAL_AXIS;
        private final VoxelShape x, z;

        Strip(Properties p, double[][] boxes) {
            super(p);
            x = shape(Direction.NORTH, boxes);
            z = shape(Direction.EAST, boxes);
            registerDefaultState(stateDefinition.any().setValue(LIT, false).setValue(AXIS, Direction.Axis.X));
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(LIT, AXIS); }
        @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(AXIS, c.getHorizontalDirection().getAxis()); }
        @Override public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return s.getValue(AXIS) == Direction.Axis.X ? x : z; }
        @Override public BlockState rotate(BlockState s, Rotation r) { return r == Rotation.NONE || r == Rotation.CLOCKWISE_180 ? s : s.cycle(AXIS); }
    }

    /** Light in mid air, for a room too high for its ceiling lamps. It is only there for who holds one. */
    public static final class Halo extends Service {
        Halo(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(LIT, false));
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(LIT); }
        @Override public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return c.isHoldingItem(asItem()) ? Shapes.block() : Shapes.empty(); }
        @Override public RenderShape getRenderShape(BlockState s) { return RenderShape.INVISIBLE; }
        @Override public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) { return true; }
    }

    /** The plate on the wall. Any of them turns the whole room on or off, and all of them show it. */
    public static final class Switch extends Service {
        public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
        private final VoxelShape[] shapes = new VoxelShape[4];

        Switch(Properties p, double[][] boxes) {
            super(p);
            for (Direction d : Direction.Plane.HORIZONTAL) shapes[d.get2DDataValue()] = shape(d, boxes);
            registerDefaultState(stateDefinition.any().setValue(LIT, false).setValue(FACING, Direction.NORTH));
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) { b.add(LIT, FACING); }
        @Override public BlockState getStateForPlacement(BlockPlaceContext c) { return defaultBlockState().setValue(FACING, c.getClickedFace().getAxis().isHorizontal() ? c.getClickedFace() : c.getHorizontalDirection().getOpposite()); }
        @Override public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return shapes[s.getValue(FACING).get2DDataValue()]; }
        @Override public BlockState rotate(BlockState s, Rotation r) { return s.setValue(FACING, r.rotate(s.getValue(FACING))); }
        @Override public BlockState mirror(BlockState s, Mirror m) { return s.setValue(FACING, m.mirror(s.getValue(FACING))); }

        @Override public InteractionResult use(BlockState s, Level l, BlockPos p, Player who, InteractionHand hand, BlockHitResult hit) {
            if (l instanceof ServerLevel server) {
                boolean lit = !s.getValue(LIT);
                set(server, p, lit);
                l.playSound(null, p, SoundEvents.LEVER_CLICK, SoundSource.BLOCKS, .4F, lit ? .7F : .6F);
            }
            return InteractionResult.sidedSuccess(l.isClientSide);
        }
    }

    private static VoxelShape shape(Direction d, double[][] boxes) {
        VoxelShape s = Shapes.empty();
        for (double[] b : boxes) s = Shapes.or(s, DecorBlock.turned(d, b));
        return s;
    }
}
