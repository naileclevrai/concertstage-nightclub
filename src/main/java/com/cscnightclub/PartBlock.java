package com.cscnightclub;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** The cells of an {@link Ensemble} that share a block: PART says which one, KIND which variant. No data, the whole object is part of the chunk. */
public final class PartBlock extends Block {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    /** The properties of the block under construction: its states are made before its fields. */
    private static final ThreadLocal<IntegerProperty[]> MAKING = new ThreadLocal<>();

    public final IntegerProperty part, kind;
    public final Ensemble ensemble;
    private final BlockPos[] at;
    private final VoxelShape[][] shapes;
    /** Cells that carry and can be aimed at, but that nothing bumps into: no sound ray stops on them either. */
    private final boolean[] open;

    /** {@code boxes}: for each part, its collision in pixels, front to the north. */
    static PartBlock make(Properties p, Ensemble e, int kinds, List<BlockPos> at, List<double[][]> boxes, boolean[] open) {
        IntegerProperty[] what = {IntegerProperty.create("part", 0, Math.max(at.size() - 1, 1)), kinds > 1 ? IntegerProperty.create("kind", 0, kinds - 1) : null};
        MAKING.set(what);
        try {
            return new PartBlock(p, what, e, at, boxes, open);
        } finally {
            MAKING.remove();
        }
    }

    private PartBlock(Properties p, IntegerProperty[] what, Ensemble e, List<BlockPos> at, List<double[][]> boxes, boolean[] open) {
        super(p);
        part = what[0];
        kind = what[1];
        ensemble = e;
        this.open = open;
        this.at = at.toArray(BlockPos[]::new);
        shapes = new VoxelShape[4][at.size()];
        for (Direction d : Direction.Plane.HORIZONTAL)
            for (int i = 0; i < at.size(); i++) {
                VoxelShape s = Shapes.empty();
                for (double[] b : boxes.get(i)) s = Shapes.or(s, DecorBlock.turned(d, b));
                shapes[d.get2DDataValue()][i] = s;
            }
        BlockState s = stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(part, 0);
        registerDefaultState(kind == null ? s : s.setValue(kind, 0));
    }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, MAKING.get()[0]);
        if (MAKING.get()[1] != null) b.add(MAKING.get()[1]);
    }

    /** A block with one part still has two values of PART: the second one is never placed. */
    private int part(BlockState s) { return Math.min(s.getValue(part), at.length - 1); }

    /** The central block of the object this cell belongs to. */
    public BlockPos origin(BlockState s, BlockPos p) { return p.subtract(Ensemble.turned(at[part(s)], s.getValue(FACING))); }

    @Override public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return shapes[s.getValue(FACING).get2DDataValue()][part(s)]; }
    @Override public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return open[part(s)] ? Shapes.empty() : getShape(s, l, p, c); }
    @Override public VoxelShape getBlockSupportShape(BlockState s, BlockGetter l, BlockPos p) { return getShape(s, l, p, CollisionContext.empty()); }
    @Override public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) { return false; }
    @Override public BlockState rotate(BlockState s, Rotation r) { return s.setValue(FACING, r.rotate(s.getValue(FACING))); }

    /** Thin steel: light goes through every cell, and a full cell does not darken the drawing of the next one. */
    @Override public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) { return true; }
    @Override public int getLightBlock(BlockState s, BlockGetter l, BlockPos p) { return 0; }
    @Override public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) { return 1; }

    @Override public void onRemove(BlockState s, Level l, BlockPos p, BlockState next, boolean moving) {
        super.onRemove(s, l, p, next, moving);
        boolean same = next.is(this) && next.getValue(FACING) == s.getValue(FACING) && next.getValue(part).equals(s.getValue(part));
        if (!l.isClientSide && !same) ensemble.clear(l, origin(s, p), s.getValue(FACING));
    }

    @Override public InteractionResult use(BlockState s, Level l, BlockPos p, Player who, InteractionHand hand, BlockHitResult hit) {
        if (ensemble.kinds < 2 || !who.isShiftKeyDown() || !who.getAbilities().instabuild || !who.getItemInHand(hand).isEmpty()) return InteractionResult.PASS;
        if (!l.isClientSide) ensemble.cycle(l, origin(s, p), s.getValue(FACING));
        return InteractionResult.sidedSuccess(l.isClientSide);
    }

    @Override public ItemStack getCloneItemStack(BlockGetter l, BlockPos p, BlockState s) { return new ItemStack(ensemble.item); }
}
