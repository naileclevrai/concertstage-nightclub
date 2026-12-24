package com.cscnightclub;

import java.util.function.Supplier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A fixed piece of furniture. Its front faces FACING; KIND picks a variant (in creative, sneak and click with an empty hand); LEFT and RIGHT say where a row goes on. */
public final class DecorBlock extends Block {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final BooleanProperty UP = BlockStateProperties.UP, DOWN = BlockStateProperties.DOWN;
    public static final BooleanProperty LEFT = BooleanProperty.create("left"), RIGHT = BooleanProperty.create("right");
    private static final IntegerProperty[] KINDS = new IntegerProperty[17];
    /** What the block under construction has: its states are made before its fields. */
    private static final ThreadLocal<Object[]> MAKING = new ThreadLocal<>();

    public final IntegerProperty kind;
    private final boolean row, frame;
    private final VoxelShape[] shapes = new VoxelShape[4];

    static DecorBlock make(Properties p, int kinds, boolean row, boolean frame, double[][] boxes) {
        if (kinds > 0 && KINDS[kinds] == null) KINDS[kinds] = IntegerProperty.create("kind", 0, kinds - 1);
        Object[] what = {kinds > 0 ? KINDS[kinds] : null, row, frame};
        MAKING.set(what);
        try {
            return new DecorBlock(p, what, boxes);
        } finally {
            MAKING.remove();
        }
    }

    private DecorBlock(Properties p, Object[] what, double[][] boxes) {
        super(p);
        kind = (IntegerProperty) what[0];
        row = (boolean) what[1];
        frame = (boolean) what[2];
        for (Direction d : Direction.Plane.HORIZONTAL) {
            VoxelShape s = Shapes.empty();
            for (double[] b : boxes) s = Shapes.or(s, turned(d, b));
            shapes[d.get2DDataValue()] = s;
        }
        BlockState s = stateDefinition.any().setValue(FACING, Direction.NORTH);
        if (kind != null) s = s.setValue(kind, 0);
        if (row || frame) s = s.setValue(LEFT, frame).setValue(RIGHT, frame);
        if (frame) s = s.setValue(UP, true).setValue(DOWN, true);
        registerDefaultState(s);
    }

    static VoxelShape turned(Direction d, double[] b) {
        return switch (d) {
            case EAST -> Block.box(16 - b[5], b[1], b[0], 16 - b[2], b[4], b[3]);
            case SOUTH -> Block.box(16 - b[3], b[1], 16 - b[5], 16 - b[0], b[4], 16 - b[2]);
            case WEST -> Block.box(b[2], b[1], 16 - b[3], b[5], b[4], 16 - b[0]);
            default -> Block.box(b[0], b[1], b[2], b[3], b[4], b[5]);
        };
    }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        Object[] what = MAKING.get();
        b.add(FACING);
        if (what[0] != null) b.add((IntegerProperty) what[0]);
        if ((boolean) what[1] || (boolean) what[2]) b.add(LEFT, RIGHT);
        if ((boolean) what[2]) b.add(UP, DOWN);
    }

    /** Joined to the pieces already there when it is put down; the neighbours keep what they are. */
    @Override public BlockState getStateForPlacement(BlockPlaceContext c) {
        Direction f = c.getHorizontalDirection().getOpposite();
        BlockState s = defaultBlockState().setValue(FACING, f);
        if (!row && !frame) return s;
        Supplier<BlockPos> at = c::getClickedPos;
        s = s.setValue(LEFT, same(c, at.get().relative(f.getClockWise()), f) == row).setValue(RIGHT, same(c, at.get().relative(f.getCounterClockWise()), f) == row);
        return frame ? s.setValue(UP, !same(c, at.get().above(), f)).setValue(DOWN, !same(c, at.get().below(), f)) : s;
    }

    private boolean same(BlockPlaceContext c, BlockPos p, Direction f) {
        BlockState s = c.getLevel().getBlockState(p);
        return s.is(this) && s.getValue(FACING) == f;
    }

    @Override public InteractionResult use(BlockState s, Level l, BlockPos p, Player who, InteractionHand hand, BlockHitResult hit) {
        if (kind == null || !who.isShiftKeyDown() || !who.getAbilities().instabuild || !who.getItemInHand(hand).isEmpty()) return InteractionResult.PASS;
        if (!l.isClientSide) l.setBlock(p, s.cycle(kind), 3);
        return InteractionResult.sidedSuccess(l.isClientSide);
    }

    @Override public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return shapes[s.getValue(FACING).get2DDataValue()]; }
    @Override public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) { return false; }
    @Override public BlockState rotate(BlockState s, Rotation r) { return s.setValue(FACING, r.rotate(s.getValue(FACING))); }
    @Override public BlockState mirror(BlockState s, Mirror m) {
        BlockState t = s.setValue(FACING, m.mirror(s.getValue(FACING)));
        return m != Mirror.NONE && (row || frame) ? t.setValue(LEFT, s.getValue(RIGHT)).setValue(RIGHT, s.getValue(LEFT)) : t;
    }
}
