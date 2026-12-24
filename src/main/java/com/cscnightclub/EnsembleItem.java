package com.cscnightclub;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;

/** Puts a whole {@link Ensemble} down in one click, or says what is in the way. */
public final class EnsembleItem extends Item {
    private final Ensemble ensemble;
    private final boolean help;

    EnsembleItem(Ensemble e, boolean help) {
        super(new Properties());
        ensemble = e;
        this.help = help;
    }

    /** The front towards the player: one of the four sides, or one of the four diagonals (NORTH then means north-east). */
    private static Direction facing(Player who, UseOnContext c, boolean diagonal) {
        if (!diagonal) return c.getHorizontalDirection().getOpposite();
        int quarter = Math.floorMod((int) Math.floor((who == null ? 0 : who.getYRot()) / 90), 4);
        return Direction.from2DDataValue(quarter + 2);
    }

    @Override public InteractionResult useOn(UseOnContext c) {
        Level l = c.getLevel();
        Player who = c.getPlayer();
        BlockPlaceContext place = new BlockPlaceContext(c);
        BlockPos at = place.getClickedPos();
        Direction f = facing(who, c, ensemble.diagonal);
        int kind = 0;
        if (ensemble.mode == Ensemble.Mode.ETAGE) {
            BlockState s = l.getBlockState(c.getClickedPos());
            if (!(s.getBlock() instanceof PartBlock b) || b.ensemble != ensemble && !b.ensemble.id.equals(ensemble.onto)) return refuse(l, who, Component.translatable("cscnightclub.etage"));
            f = s.getValue(PartBlock.FACING);
            at = b.origin(s, c.getClickedPos());
            at = at.above(b.ensemble.height);
            for (BlockState t = first(l, at, f); t.getBlock() instanceof PartBlock q && q.ensemble == ensemble; t = first(l, at, f)) at = at.above();
            BlockState under = first(l, at.below(), f);
            // the lattice goes on from one level to the next, and the last level is bolted under the roof steel
            if (under.getBlock() instanceof PartBlock q && q.ensemble == ensemble) kind = 1 - (under.getValue(q.kind) & 1);
            boolean roof = true;
            for (Ensemble.Cell x : ensemble.cells) {
                BlockPos up = at.offset(Ensemble.turned(x.at(), f)).above();
                roof &= l.getBlockState(up).isFaceSturdy(l, up, Direction.DOWN);
            }
            if (roof) kind += 2;
        } else if (ensemble.mode == Ensemble.Mode.ANGLE) {
            BlockPos found = null;
            search:
            // the cell clicked is one of the tray first, then a bracket or an end of the strap
            for (int turn = 0; turn < 8; turn++) {
                Direction g = Direction.from2DDataValue(f.get2DDataValue() + turn);
                for (Ensemble.Cell x : ensemble.cells) {
                    if ((x.at().getY() == 0) != (turn < 4)) continue;
                    BlockPos o = at.subtract(Ensemble.turned(x.at(), g));
                    if (ensemble.walled(l, o, g) && ensemble.blocked(l, o, g) == null) {
                        found = o;
                        f = g;
                        break search;
                    }
                }
            }
            if (found == null) return refuse(l, who, Component.translatable("cscnightclub.murs"));
            at = found;
        } else if (c.getClickedFace() == Direction.UP) at = at.above(-ensemble.lowest()); // a ring or a moon aimed at the floor stands on it
        BlockPos no = ensemble.blocked(l, at, f);
        if (no != null) return refuse(l, who, Component.translatable("cscnightclub.place", no.getX(), no.getY(), no.getZ()));
        if (who != null && !who.mayUseItemAt(at, c.getClickedFace(), c.getItemInHand())) return InteractionResult.FAIL;
        if (!l.isClientSide) {
            ensemble.place(l, at, f, kind);
            l.playSound(null, at, SoundType.METAL.getPlaceSound(), SoundSource.BLOCKS, 1, .8F);
            if (who == null || !who.getAbilities().instabuild) c.getItemInHand().shrink(1);
        }
        return InteractionResult.sidedSuccess(l.isClientSide);
    }

    private BlockState first(Level l, BlockPos origin, Direction f) { return l.getBlockState(origin.offset(Ensemble.turned(ensemble.cells.get(0).at(), f))); }

    private static InteractionResult refuse(Level l, Player who, Component why) {
        if (who != null && !l.isClientSide) who.displayClientMessage(why, true);
        return InteractionResult.FAIL;
    }

    @Override public void appendHoverText(ItemStack s, Level l, List<Component> out, TooltipFlag flag) {
        if (help) out.add(Component.translatable(getDescriptionId() + ".aide").withStyle(ChatFormatting.GRAY));
    }
}
