package com.cscnightclub;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/** An object made of several blocks, put down and taken back in one go. Its cells are given for a front facing north (north-east when {@link #diagonal}). */
public final class Ensemble {
    /** One cell: where it is from the central block, and the block and part that draw it. */
    public record Cell(BlockPos at, PartBlock block, int part) {
        public BlockState state(Direction facing, int kind) {
            BlockState s = block.defaultBlockState().setValue(PartBlock.FACING, facing).setValue(block.part, part);
            return block.kind == null ? s : s.setValue(block.kind, kind);
        }
    }
    /** A wall it needs: the block at {@code at} must be full on its {@code face}. */
    public record Wall(BlockPos at, Direction face) {}
    public enum Mode { SOL, ANGLE, ETAGE }

    public final String id;
    public final Mode mode;
    public final boolean diagonal;
    /** For {@link Mode#ETAGE}: what the first level stands on. */
    public final String onto;
    public final List<Cell> cells = new ArrayList<>();
    public final List<Wall> walls = new ArrayList<>();
    public Item item;
    public int height, kinds = 1;
    /** Set while the cells of an ensemble take each other away. */
    private static boolean clearing;

    Ensemble(String id, Mode mode, boolean diagonal, String onto) {
        this.id = id;
        this.mode = mode;
        this.diagonal = diagonal;
        this.onto = onto;
    }

    /** Height of its lowest cell, seen from its central block: 0, or less for what is centred on a wall. */
    public int lowest() { return cells.stream().mapToInt(c -> c.at.getY()).min().orElse(0); }

    public static BlockPos turned(BlockPos p, Direction facing) {
        return switch (facing) {
            case EAST -> new BlockPos(-p.getZ(), p.getY(), p.getX());
            case SOUTH -> new BlockPos(-p.getX(), p.getY(), -p.getZ());
            case WEST -> new BlockPos(p.getZ(), p.getY(), -p.getX());
            default -> p;
        };
    }

    static Direction turned(Direction d, Direction facing) {
        return Direction.from2DDataValue(d.get2DDataValue() + facing.get2DDataValue() + 2);
    }

    private static boolean is(BlockState s, Cell c, Direction facing) {
        return s.is(c.block) && s.getValue(PartBlock.FACING) == facing && s.getValue(c.block.part) == c.part;
    }

    /** The first cell that cannot be taken, or null. */
    public BlockPos blocked(Level l, BlockPos origin, Direction facing) {
        for (Cell c : cells) {
            BlockPos p = origin.offset(turned(c.at, facing));
            if (l.isOutsideBuildHeight(p) || !l.getBlockState(p).canBeReplaced() || !l.isUnobstructed(c.state(facing, 0), p, net.minecraft.world.phys.shapes.CollisionContext.empty())) return p;
        }
        return null;
    }

    public boolean walled(BlockGetter l, BlockPos origin, Direction facing) {
        for (Wall w : walls) {
            BlockPos p = origin.offset(turned(w.at, facing));
            if (!l.getBlockState(p).isFaceSturdy(l, p, turned(w.face, facing))) return false;
        }
        return true;
    }

    public void place(Level l, BlockPos origin, Direction facing, int kind) {
        for (Cell c : cells) l.setBlock(origin.offset(turned(c.at, facing)), c.state(facing, kind), 3);
    }

    /** One of its cells is gone: the others follow, without drops of their own. */
    void clear(Level l, BlockPos origin, Direction facing) {
        if (clearing) return;
        clearing = true;
        try {
            for (Cell c : cells) {
                BlockPos p = origin.offset(turned(c.at, facing));
                if (is(l.getBlockState(p), c, facing)) l.setBlock(p, Blocks.AIR.defaultBlockState(), 35);
            }
        } finally {
            clearing = false;
        }
    }

    void cycle(Level l, BlockPos origin, Direction facing) {
        for (Cell c : cells) {
            if (c.block.kind == null) continue;
            BlockPos p = origin.offset(turned(c.at, facing));
            BlockState s = l.getBlockState(p);
            if (is(s, c, facing)) l.setBlock(p, s.cycle(c.block.kind), 3);
        }
    }
}
