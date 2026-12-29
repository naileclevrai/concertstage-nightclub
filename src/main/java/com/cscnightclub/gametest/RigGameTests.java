package com.cscnightclub.gametest;

import com.cscnightclub.DecorBlock;
import com.cscnightclub.Ensemble;
import com.cscnightclub.Nightclub;
import com.cscnightclub.PartBlock;
import com.mojang.authlib.GameProfile;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** The rig: put down and taken back whole each way round, load bearing, and tried with the real loudspeakers when PAcraft is there. */
@GameTestHolder("cscnightclub")
@PrefixGameTestTemplate(false)
public final class RigGameTests {
    private static final int SIZE = 15, HIGH = 20;
    /** The central block of what is tried, its floor just below. */
    private static final BlockPos AT = new BlockPos(7, 4, 7);

    private static FakePlayer player(GameTestHelper h) {
        FakePlayer p = new FakePlayer(h.getLevel(), new GameProfile(UUID.randomUUID(), "rigger"));
        p.getAbilities().mayBuild = true;
        return p;
    }

    /** The way a player looks to get this front: straight at it, or along the diagonal. */
    private static float yaw(Ensemble e, Direction front) { return e.diagonal ? Direction.from2DDataValue(front.get2DDataValue() + 2).toYRot() + 45 : front.getOpposite().toYRot(); }

    private static boolean click(GameTestHelper h, FakePlayer p, Item item, int count, BlockPos on, Direction face, float yaw) {
        BlockPos at = h.absolutePos(on);
        p.setYRot(yaw);
        p.setPos(Vec3.atBottomCenterOf(h.absolutePos(new BlockPos(0, 17, 0))));
        p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(item, count));
        return p.getMainHandItem().useOn(new UseOnContext(p, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(at).add(Vec3.atLowerCornerOf(face.getNormal()).scale(.5)), face, at, false))).consumesAction();
    }

    private static void empty(GameTestHelper h) {
        for (BlockPos q : BlockPos.betweenClosed(0, 1, 0, SIZE - 1, HIGH - 1, SIZE - 1)) if (!h.getBlockState(q).isAir()) h.setBlock(q, Blocks.AIR);
        drops(h).forEach(ItemEntity::discard);
        for (BlockPos q : BlockPos.betweenClosed(0, AT.getY() - 1, 0, SIZE - 1, AT.getY() - 1, SIZE - 1)) h.setBlock(q, Blocks.SMOOTH_STONE);
    }

    private static List<ItemEntity> drops(GameTestHelper h) { return h.getLevel().getEntitiesOfClass(ItemEntity.class, new AABB(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(SIZE, HIGH, SIZE)))); }

    private static int count(GameTestHelper h) {
        int n = 0;
        for (BlockPos q : BlockPos.betweenClosed(0, AT.getY(), 0, SIZE - 1, HIGH - 1, SIZE - 1)) if (h.getBlockState(q).getBlock() instanceof PartBlock) n++;
        return n;
    }

    /** Puts {@code id} down with its item, on what it needs, and checks every cell. Gives its central block. */
    private static BlockPos put(GameTestHelper h, FakePlayer p, String id, Direction front) {
        Ensemble e = Nightclub.ENSEMBLES.get(id);
        BlockPos at = e.mode == Ensemble.Mode.SOL ? AT.above(-e.lowest()) : AT, on = AT.below();
        Direction face = Direction.UP;
        if (e.mode == Ensemble.Mode.ETAGE) {
            BlockPos under = put(h, p, e.onto, front);
            at = under.above(Nightclub.ENSEMBLES.get(e.onto).height);
            on = under.offset(Ensemble.turned(Nightclub.ENSEMBLES.get(e.onto).cells.get(0).at(), front));
        }
        if (e.mode == Ensemble.Mode.ANGLE) {
            at = AT.above(3);
            for (Ensemble.Wall w : e.walls)
                for (int k = -4; k <= 4; k++)
                    for (int y = 0; y < 6; y++) {
                        BlockPos foot = AT.offset(w.at().getX() == -2 ? new BlockPos(-2, y, k) : new BlockPos(k, y, 2));
                        BlockPos q = foot.subtract(AT);
                        h.setBlock(AT.offset(Ensemble.turned(q, front)), Blocks.STONE_BRICKS);
                    }
            // a click on the wall behind it, at the height of the shelf
            on = at.offset(Ensemble.turned(new BlockPos(-2, 0, 0), front));
            face = front.getClockWise() == Direction.EAST ? Direction.EAST : switch (front) { case EAST -> Direction.SOUTH; case SOUTH -> Direction.WEST; case WEST -> Direction.NORTH; default -> Direction.EAST; };
        }
        int before = count(h);
        h.assertTrue(click(h, p, Nightclub.ITEMS.get(id), 1, on, face, yaw(e, front)), id + " not placed, front " + front);
        h.assertTrue(p.getMainHandItem().isEmpty(), id + " did not use its item");
        for (Ensemble.Cell c : e.cells) {
            BlockState s = h.getBlockState(at.offset(Ensemble.turned(c.at(), front)));
            h.assertTrue(s.is(c.block()) && s.getValue(PartBlock.FACING) == front && s.getValue(c.block().part) == c.part(), id + " " + front + ": " + s + " instead of part " + c.part() + " of " + c.block());
        }
        h.assertTrue(count(h) - before == e.cells.size(), id + " left something else");
        return at;
    }

    @GameTest(template = "grande", batch = "rig", timeoutTicks = 200) public static void everyPieceComesAndGoesWhole(GameTestHelper h) {
        FakePlayer p = player(h);
        for (Ensemble e : Nightclub.ENSEMBLES.values())
            if (!tooWide(e)) for (Direction front : Direction.Plane.HORIZONTAL)
                for (int taken : new int[]{0, e.cells.size() / 2, e.cells.size() - 1}) {
                    empty(h);
                    BlockPos at = put(h, p, e.id, front);
                    int others = count(h) - e.cells.size();
                    h.getLevel().destroyBlock(h.absolutePos(at.offset(Ensemble.turned(e.cells.get(taken).at(), front))), true);
                    h.assertTrue(count(h) == others, e.id + " " + front + ": " + (count(h) - others) + " cells left behind");
                    List<ItemEntity> d = drops(h);
                    h.assertTrue(d.size() == 1 && d.get(0).getItem().is(e.item) && d.get(0).getItem().getCount() == 1, e.id + " " + front + " drops " + d);
                }
        empty(h);
        h.succeed();
    }

    private static boolean tooWide(Ensemble e) { return e.cells.stream().anyMatch(c -> Math.max(Math.abs(c.at().getX()), Math.abs(c.at().getZ())) > SIZE / 2 || c.at().getY() - e.lowest() >= HIGH - AT.getY()); }

    /** What does not fit the usual room: the ring of the facade, 21 blocks across. */
    @GameTest(template = "immense", batch = "rig", timeoutTicks = 200) public static void theGreatRingComesAndGoesWhole(GameTestHelper h) {
        FakePlayer p = player(h);
        List<String> seen = new ArrayList<>();
        BlockPos floor = new BlockPos(12, 1, 12);
        h.setBlock(floor, Blocks.SMOOTH_STONE);
        AABB room = new AABB(h.absolutePos(BlockPos.ZERO), h.absolutePos(new BlockPos(25, 26, 25)));
        for (Ensemble e : Nightclub.ENSEMBLES.values()) {
            if (!tooWide(e)) continue;
            seen.add(e.id);
            BlockPos at = floor.above(1 - e.lowest());
            for (Direction front : Direction.Plane.HORIZONTAL)
                for (int taken : new int[]{0, e.cells.size() / 2, e.cells.size() - 1}) {
                    h.assertTrue(click(h, p, e.item, 1, floor, Direction.UP, yaw(e, front)) && p.getMainHandItem().isEmpty(), e.id + " not placed, front " + front);
                    for (Ensemble.Cell c : e.cells) {
                        BlockState s = h.getBlockState(at.offset(Ensemble.turned(c.at(), front)));
                        h.assertTrue(s.is(c.block()) && s.getValue(PartBlock.FACING) == front && s.getValue(c.block().part) == c.part(), e.id + " " + front + ": " + s + " instead of part " + c.part() + " of " + c.block());
                    }
                    h.getLevel().destroyBlock(h.absolutePos(at.offset(Ensemble.turned(e.cells.get(taken).at(), front))), true);
                    for (BlockPos q : BlockPos.betweenClosed(0, 1, 0, 24, 25, 24)) h.assertTrue(q.equals(floor) || h.getBlockState(q).isAir(), e.id + " " + front + ": left behind at " + q);
                    List<ItemEntity> d = h.getLevel().getEntitiesOfClass(ItemEntity.class, room);
                    h.assertTrue(d.size() == 1 && d.get(0).getItem().is(e.item) && d.get(0).getItem().getCount() == 1, e.id + " " + front + " drops " + d);
                    d.forEach(ItemEntity::discard);
                }
        }
        System.out.println("[F1] grandes pieces essayees : " + seen);
        h.assertTrue(!seen.isEmpty(), "nothing wide to try");
        h.succeed();
    }

    @GameTest(template = "grande", batch = "rig") public static void itBearsAndStaysOpen(GameTestHelper h) {
        FakePlayer p = player(h);
        for (Direction front : Direction.Plane.HORIZONTAL) {
            for (Object[] t : new Object[][]{{"portique_f1", 3, 16}, {"support_f1_dj", 0, 2}, {"plateau_f1_c", 0, 1}, {"niche_f1_c", 0, 6}}) {
                empty(h);
                BlockPos at = put(h, p, (String) t[0], front);
                int y = (int) t[1], full = 0;
                BlockPos top = h.absolutePos(at.above(y));
                h.assertTrue(h.getLevel().getBlockState(top).isFaceSturdy(h.getLevel(), top, Direction.UP), t[0] + " " + front + ": centre of level " + y + " does not bear");
                h.assertTrue(h.getLevel().getBlockState(top).getShape(h.getLevel(), top).max(Direction.Axis.Y) == 1, t[0] + ": top is not level with the block");
                for (BlockPos q : BlockPos.betweenClosed(top.offset(-2, 0, -2), top.offset(2, 0, 2))) if (h.getLevel().getBlockState(q).getBlock() instanceof PartBlock && h.getLevel().getBlockState(q).isFaceSturdy(h.getLevel(), q, Direction.UP)) full++;
                h.assertTrue(full >= (int) t[2], t[0] + " level " + y + ": " + full + " bearing blocks");
                if (t[0].equals("portique_f1")) {
                    // the three blocks under the tray and the three above, over the nine central cells and all the way to the open front, stop nobody: air, the steel edge, the grille
                    for (int up : new int[]{-3, -2, -1, 1, 2, 3})
                        for (BlockPos q : BlockPos.betweenClosed(-1, 0, -2, 2, 0, 1)) h.assertTrue(h.getBlockState(at.above(y + up).offset(Ensemble.turned(q.immutable(), front))).getCollisionShape(h.getLevel(), top).isEmpty() || q.getX() - q.getZ() < 2 && Math.max(Math.abs(q.getX()), Math.abs(q.getZ())) == 2, "something in the opening at " + q + " +" + up);
                }
            }
        }
        empty(h);
        h.succeed();
    }

    @GameTest(template = "grande", batch = "rig") public static void hangersClimbToTheRoof(GameTestHelper h) {
        FakePlayer p = player(h);
        Item item = Nightclub.ITEMS.get("suspente_f1");
        Ensemble e = Nightclub.ENSEMBLES.get("suspente_f1");
        empty(h);
        h.assertTrue(!click(h, p, item, 1, AT.below(), Direction.UP, 0) && count(h) == 0, "hangers stood on the floor");
        BlockPos at = put(h, p, "portique_f1", Direction.NORTH), steel = at.offset(Nightclub.ENSEMBLES.get("portique_f1").cells.get(0).at());
        for (BlockPos q : BlockPos.betweenClosed(4, AT.getY() + 12, 4, 10, AT.getY() + 12, 10)) h.setBlock(q, Blocks.IRON_BLOCK);
        for (int i = 0; i < 4; i++) {
            h.assertTrue(click(h, p, item, 1, steel, Direction.UP, 123), "level " + i + " refused");
            BlockState s = h.getBlockState(at.above(8 + i).offset(e.cells.get(0).at()));
            h.assertTrue(s.getBlock() instanceof PartBlock b && b.ensemble == e && s.getValue(b.kind) == (i & 1) + (i == 3 ? 2 : 0), "level " + i + ": " + s);
        }
        h.assertTrue(!click(h, p, item, 1, steel, Direction.UP, 0), "a level went through the roof");
        empty(h);
        h.succeed();
    }

    @GameTest(template = "grande", batch = "rig") public static void nothingIsHalfPlaced(GameTestHelper h) {
        FakePlayer p = player(h);
        for (String id : new String[]{"portique_f1", "niche_f1_c"}) {
            Ensemble e = Nightclub.ENSEMBLES.get(id);
            empty(h);
            h.setBlock(AT.offset(e.cells.get(e.cells.size() - 1).at()), Blocks.GOLD_BLOCK);
            h.assertTrue(!click(h, p, e.item, 1, AT.below(), Direction.UP, yaw(e, Direction.NORTH)) && count(h) == 0 && p.getMainHandItem().getCount() == 1, id + " half placed");
        }
        empty(h);
        h.assertTrue(!click(h, p, Nightclub.ITEMS.get("plateau_f1_c"), 1, AT.below(), Direction.UP, 45) && count(h) == 0, "a shelf without walls");
        empty(h);
        h.succeed();
    }

    /** Whatever the wall and the height clicked, the corner shelf goes up at that height, not a block above or below. */
    @GameTest(template = "grande", batch = "rig") public static void theShelfGoesWhereItIsAimed(GameTestHelper h) {
        FakePlayer p = player(h);
        Ensemble e = Nightclub.ENSEMBLES.get("plateau_f1_c");
        for (Direction front : Direction.Plane.HORIZONTAL)
            for (int y = 2; y <= 4; y++)
                for (Object[] c : new Object[][]{{new BlockPos(-2, 0, 0), Direction.EAST}, {new BlockPos(-2, 0, 1), Direction.EAST}, {new BlockPos(0, 0, 2), Direction.NORTH}, {new BlockPos(-1, 0, 2), Direction.NORTH}}) {
                    empty(h);
                    for (int k = -4; k <= 4; k++)
                        for (int up = 0; up < 8; up++) {
                            h.setBlock(AT.offset(Ensemble.turned(new BlockPos(-2, up, k), front)), Blocks.STONE_BRICKS);
                            h.setBlock(AT.offset(Ensemble.turned(new BlockPos(k, up, 2), front)), Blocks.STONE_BRICKS);
                        }
                    BlockPos want = AT.above(y);
                    BlockPos out = Ensemble.turned(BlockPos.ZERO.relative((Direction) c[1]), front);
                    h.assertTrue(click(h, p, e.item, 1, want.offset(Ensemble.turned((BlockPos) c[0], front)), Direction.fromDelta(out.getX(), out.getY(), out.getZ()), yaw(e, front)), "shelf refused at " + y + " " + front);
                    for (Ensemble.Cell x : e.cells) h.assertTrue(h.getBlockState(want.offset(Ensemble.turned(x.at(), front))).is(x.block()), "aimed at level " + y + " by " + c[0] + ", " + front + ": the shelf is not there");
                    h.assertTrue(count(h) == e.cells.size(), "something else than one shelf");
                }
        empty(h);
        h.succeed();
    }

    @GameTest(template = "vide", batch = "rig") public static void everyStateIsSound(GameTestHelper h) {
        BlockPos a = h.absolutePos(new BlockPos(3, 2, 3));
        Nightclub.BLOCKS.forEach((id, b) -> {
            if (!(b instanceof PartBlock) && !(b instanceof DecorBlock)) return; // solidBlocksAreSolid and ServiceGameTests look at those
            h.assertTrue(b.getStateDefinition().getPossibleStates().size() <= 128, id + " has too many states");
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                h.assertTrue(!s.hasBlockEntity(), id + " keeps data");
                h.assertTrue(!s.isSolidRender(h.getLevel(), a), id + " hides its neighbours");
                h.assertTrue(!s.getShape(h.getLevel(), a).isEmpty(), id + " cannot be aimed at");
                h.assertTrue(b instanceof PartBlock || s.hasProperty(DecorBlock.FACING), id + " has no front");
            }
        });
        h.succeed();
    }

    /** The plain cubes and slabs: no data, no front, and really opaque, so that they hide faces and stop the sound */
    @GameTest(template = "vide", batch = "rig") public static void solidBlocksAreSolid(GameTestHelper h) {
        BlockPos a = h.absolutePos(new BlockPos(3, 2, 3));
        List<String> cubes = new ArrayList<>();
        int[] slabs = {0};
        Nightclub.BLOCKS.forEach((id, b) -> {
            if (b instanceof PartBlock || b instanceof DecorBlock || b instanceof com.cscnightclub.Service || Nightclub.TWINS.containsKey(id)) return;
            boolean slab = b instanceof net.minecraft.world.level.block.SlabBlock;
            h.assertTrue(b.getStateDefinition().getPossibleStates().size() <= 128, id + " has too many states");
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                h.assertTrue(!s.hasBlockEntity(), id + " keeps data");
                h.assertTrue(!s.getShape(h.getLevel(), a).isEmpty(), id + " cannot be aimed at");
                boolean full = !slab || s.getValue(net.minecraft.world.level.block.SlabBlock.TYPE) == net.minecraft.world.level.block.state.properties.SlabType.DOUBLE;
                h.assertTrue(s.isSolidRender(h.getLevel(), a) == full, id + (full ? " does not hide its neighbours: " : " hides too much: ") + s);
            }
            if (slab) slabs[0]++;
            else cubes.add(id);
        });
        h.assertTrue(cubes.equals(List.of("laiton_brosse", "laiton_sombre")) && slabs[0] == 2, "unexpected plain blocks: " + cubes + ", " + slabs[0] + " slabs");
        h.succeed();
    }

    // ---- the real loudspeakers
    private record Stack(String rig, int up, boolean turned, String... boxes) {}
    private static final Stack[] STACKS = {new Stack("portique_f1", 0, true, "f221", "f221"), new Stack("portique_f1", 4, true, "ds15", "ds210"), new Stack("support_f1_dj", 1, false, "res2"), new Stack("plateau_f1_c", 1, true, "res2"), new Stack("niche_f1_c", 1, false, "f218")};

    private static Item pacraft(String id) { return BuiltInRegistries.ITEM.get(new ResourceLocation("pacraft", id)); }

    private static boolean box(BlockState s) { return BuiltInRegistries.BLOCK.getKey(s.getBlock()).getNamespace().equals("pacraft"); }

    private static int heading(GameTestHelper h, BlockPos q) {
        try {
            // a stacked box is drawn, and heard, with the heading of its whole column
            Class<?> rig = Class.forName("com.nailec.pacraft.rig.Rig");
            Object column = rig.getMethod("column", BlockGetter.class, BlockPos.class).invoke(null, h.getLevel(), h.absolutePos(q));
            return Math.floorMod((int) column.getClass().getMethod("heading", BlockGetter.class).invoke(column, h.getLevel()), 360);
        } catch (ReflectiveOperationException x) {
            throw new IllegalStateException(x);
        }
    }

    private static final double EYE = 1.62;
    /** What the sound engine does: a ray from the listener's eyes to the middle of the box. Anything met more than 1.25 blocks short of it muffles the box. */
    private static BlockState muffler(GameTestHelper h, FakePlayer p, Vec3 from, Vec3 to) {
        BlockHitResult hit = h.getLevel().clip(new net.minecraft.world.level.ClipContext(from, to, net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, p));
        return hit.getType() == net.minecraft.world.phys.HitResult.Type.MISS || hit.getLocation().distanceTo(to) < 1.25 ? null : h.getLevel().getBlockState(hit.getBlockPos());
    }

    private static void loudspeakers(GameTestHelper h, Direction front) {
        if (!ModList.get().isLoaded("pacraft")) {
            System.out.println("[F1] PAcraft absent : essai avec les enceintes NON FAIT");
            h.succeed();
            return;
        }
        FakePlayer p = player(h);
        play(h, p, front, 0);
    }

    /** One rig after the other: the boxes go up by hand, stand for a second, touch nothing, and leave. */
    private static void play(GameTestHelper h, FakePlayer p, Direction front, int turn) {
        String[] rigs = {"portique_f1", "support_f1_dj", "plateau_f1_c", "niche_f1_c"};
        if (turn == rigs.length) {
            empty(h);
            h.succeed();
            return;
        }
        String rig = rigs[turn];
        empty(h);
        BlockPos at = put(h, p, rig, front);
        int cells = count(h);
        List<BlockPos> up = new ArrayList<>();
        List<String> names = new ArrayList<>();
        // three ticks between two gestures: PAcraft only knows where a new box stands on the next tick
        int when = 0;
        for (Stack s : STACKS) {
            if (!s.rig.equals(rig)) continue;
            for (int k = 0; k < s.boxes.length; k++, when += 6) {
                int i = k;
                h.runAfterDelay(1 + when, () -> {
                BlockPos q = at.above(s.up + i);
                p.setShiftKeyDown(false);
                h.assertTrue(click(h, p, pacraft(s.boxes[i]), 1, q.below(), Direction.UP, front.getOpposite().toYRot()), s.boxes[i] + " refused on " + rig + " " + front);
                up.add(q);
                names.add(s.boxes[i]);
                });
                if (i == 0 && s.turned) h.runAfterDelay(4 + when, () -> {
                    BlockPos q = at.above(s.up);
                    // nine notches of the wrench, sneaking: 45 degrees clockwise
                    p.setShiftKeyDown(true);
                    for (int n = 0; n < 9; n++) h.assertTrue(click(h, p, pacraft("wrench"), 1, q, Direction.UP, 0), "the wrench does not turn the " + s.boxes[i]);
                    p.setShiftKeyDown(false);
                });
            }
        }
        if (rig.equals("plateau_f1_c")) h.runAfterDelay(when, () -> {
            // the strap goes round the box: empty hand, sneaking, in creative
            BlockState tray = h.getBlockState(at);
            p.getAbilities().instabuild = true;
            p.setShiftKeyDown(true);
            p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
            h.assertTrue(tray.use(h.getLevel(), p, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(h.absolutePos(at)), Direction.UP, h.absolutePos(at), false)).consumesAction(), "the strap does not move");
            p.setShiftKeyDown(false);
            p.getAbilities().instabuild = false;
            for (BlockPos r : BlockPos.betweenClosed(0, 1, 0, SIZE - 1, HIGH - 1, SIZE - 1)) if (h.getBlockState(r).getBlock() instanceof PartBlock b) h.assertTrue(h.getBlockState(r).getValue(b.kind) == 1, "the strap is not fastened at " + r);
        });
        h.runAfterDelay(when + 20, () -> {
            int want = (front.get2DDataValue() + 2) % 4 * 90;
            for (int i = 0; i < up.size(); i++) {
                BlockPos q = up.get(i), a = h.absolutePos(q);
                BlockState s = h.getBlockState(q);
                h.assertTrue(BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath().equals(names.get(i)), names.get(i) + " fell off " + rig + " " + front + ": " + s);
                int turned = Nightclub.ENSEMBLES.get(rig).diagonal ? 45 : 0;
                h.assertTrue(heading(h, q) == want + turned, names.get(i) + " heads " + heading(h, q) + " instead of " + (want + turned));
                VoxelShape shape = s.getShape(h.getLevel(), a);
                h.assertTrue(!shape.isEmpty(), names.get(i) + " has no shape");
                for (BlockPos r : BlockPos.betweenClosed(q.offset(-3, -4, -3), q.offset(3, 5, 3))) {
                    BlockState t = h.getBlockState(r);
                    if (!(t.getBlock() instanceof PartBlock)) continue;
                    VoxelShape other = t.getShape(h.getLevel(), h.absolutePos(r)).move(r.getX() - q.getX(), r.getY() - q.getY(), r.getZ() - q.getZ());
                    h.assertTrue(!Shapes.joinIsNotEmpty(shape, other, BooleanOp.AND), names.get(i) + " cuts " + t + " at " + r.subtract(at) + " " + shape.bounds() + " / " + other.bounds());
                }
                System.out.println("[F1] " + rig + " " + front + " : " + names.get(i) + " tient en " + q.subtract(at).toShortString() + ", cap " + heading(h, q) + ", forme " + shape.bounds());
            }
            // from the floor in front of it, nothing of the rig stands before the boxes that are not subs
            int floor = rig.equals("plateau_f1_c") ? -3 : rig.equals("support_f1_dj") ? 1 : 0, rays = 0, cut = 0;
            for (int i = 0; i < up.size(); i++) {
                if (names.get(i).startsWith("f2")) continue;
                Vec3 to = Vec3.atCenterOf(h.absolutePos(up.get(i)));
                for (int a = -60; a <= 60; a += 10)
                    for (double d = 2.5; d <= 6.5; d += .5) {
                        double w = Math.toRadians(want + (rig.equals("support_f1_dj") ? 0 : 45) + a);
                        Vec3 c = Vec3.atBottomCenterOf(h.absolutePos(at.offset(0, floor, 0))), from = c.add(d * Math.sin(w), EYE, -d * Math.cos(w));
                        BlockState m = muffler(h, p, from, to);
                        rays++;
                        if (m != null && m.getBlock() instanceof PartBlock) cut++;
                        h.assertTrue(m == null || !m.isSolidRender(h.getLevel(), h.absolutePos(at)), names.get(i) + " behind a solid block " + m);
                    }
            }
            System.out.println("[F1] " + rig + " " + front + " : son, " + cut + " rayons coupes par le rig sur " + rays);
            h.assertTrue(cut == 0, rig + " " + front + " muffles " + cut + " rays of " + rays);
            // taken back by hand, from the top
            for (int i = up.size() - 1; i >= 0; i--) {
                drops(h).forEach(ItemEntity::discard);
                h.assertTrue(p.gameMode.destroyBlock(h.absolutePos(up.get(i))) && h.getBlockState(up.get(i)).isAir(), names.get(i) + " cannot be taken off " + rig);
                for (int k = 0; k < i; k++) h.assertTrue(box(h.getBlockState(up.get(k))), names.get(k) + " left with the " + names.get(i));
                h.assertTrue(count(h) == cells, rig + " lost cells with the " + names.get(i));
                System.out.println("[F1] " + rig + " " + front + " : " + names.get(i) + " retiree, rend " + drops(h).stream().map(d -> d.getItem().toString()).toList());
            }
            for (BlockPos r : BlockPos.betweenClosed(0, 1, 0, SIZE - 1, HIGH - 1, SIZE - 1)) h.assertTrue(!box(h.getBlockState(r)), "a loudspeaker is left at " + r);
            h.assertTrue(count(h) == cells, rig + " lost " + (cells - count(h)) + " cells with the loudspeakers");
            play(h, p, front, turn + 1);
        });
    }

    // ---- the plan of the club itself: every box, on its own rig, at its own height and heading
    private static int num(com.google.gson.JsonObject o, String k) { return o.get(k).getAsInt(); }

    private static Direction heads(int cap) { return Direction.from2DDataValue(cap / 90 + 2); }

    @GameTest(template = "grande", batch = "plan", timeoutTicks = 1200) public static void everyBoxOfThePlanStands(GameTestHelper h) throws java.io.IOException {
        String file = System.getProperty("cscnightclub.plan");
        if (!ModList.get().isLoaded("pacraft") || file == null) {
            System.out.println("[PLAN] essai NON FAIT");
            h.succeed();
            return;
        }
        com.google.gson.JsonObject plan = com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(java.nio.file.Path.of(file))).getAsJsonObject();
        List<com.google.gson.JsonObject> boxes = new ArrayList<>(), spots = new ArrayList<>();
        plan.getAsJsonArray("enceintes").forEach(x -> boxes.add(x.getAsJsonObject()));
        boxes.removeIf(b -> !List.of("pacraft:f221", "pacraft:ds15", "pacraft:ds210", "pacraft:res2", "pacraft:f218").contains(b.get("modele").getAsString()));
        boxes.sort(java.util.Comparator.comparingInt(b -> num(b, "y")));
        plan.getAsJsonArray("rig_f1").forEach(x -> spots.add(x.getAsJsonObject()));
        plan.getAsJsonArray("niches_subs").forEach(x -> spots.add(x.getAsJsonObject()));
        spot(h, player(h), spots, boxes, 0);
    }

    private static void spot(GameTestHelper h, FakePlayer p, List<com.google.gson.JsonObject> spots, List<com.google.gson.JsonObject> boxes, int n) {
        empty(h);
        if (n == spots.size()) {
            h.assertTrue(boxes.isEmpty(), "boxes of the plan without a rig: " + boxes);
            System.out.println("[PLAN] " + n + " emplacements essayes, aucune enceinte sans support");
            h.succeed();
            return;
        }
        com.google.gson.JsonObject r = spots.get(n);
        String name = r.get("id").getAsString();
        boolean bay = r.has("x0");
        BlockPos o, at;
        List<com.google.gson.JsonObject> mine = new ArrayList<>();
        if (bay) {
            // solid walls all round and above, open to the east
            o = new BlockPos(num(r, "x0"), num(r, "y0"), num(r, "z0"));
            at = new BlockPos(5, AT.getY(), 3);
            BlockPos far = at.offset(num(r, "x1") - o.getX(), num(r, "y1") - o.getY(), num(r, "z1") - o.getZ());
            for (BlockPos q : BlockPos.betweenClosed(at.offset(-1, 0, -1), far.offset(0, 1, 1))) h.setBlock(q, Blocks.STONE_BRICKS);
            for (BlockPos q : BlockPos.betweenClosed(at, far)) h.setBlock(q, Blocks.AIR);
            for (var b : boxes) if (num(b, "x") >= o.getX() && num(b, "x") <= num(r, "x1") && num(b, "z") >= o.getZ() && num(b, "z") <= num(r, "z1")) mine.add(b);
        } else {
            com.google.gson.JsonObject c = r.getAsJsonObject("centre");
            o = new BlockPos(num(c, "x"), num(c, "y"), num(c, "z"));
            String id = switch (r.get("type").getAsString()) { case "portique" -> "portique_f1"; case "support cabine" -> "support_f1_dj"; case "plateau club 2" -> "plateau_f1_c"; case "niche club 2" -> "niche_f1_c"; default -> throw new IllegalStateException(r.toString()); };
            at = put(h, p, id, Direction.byName(r.get("facing").getAsString()));
            for (var b : boxes) if (num(b, "x") == o.getX() && num(b, "z") == o.getZ()) mine.add(b);
        }
        h.assertTrue(!mine.isEmpty(), name + " carries nothing in the plan");
        boxes.removeAll(mine);
        int cells = count(h), when = 1;
        List<BlockPos> up = new ArrayList<>();
        for (var b : mine) {
            BlockPos q = at.offset(num(b, "x") - o.getX(), num(b, "y") - o.getY(), num(b, "z") - o.getZ());
            Item item = pacraft(b.get("modele").getAsString().substring(8));
            int cap = num(b, "orientation_deg");
            boolean stacked = up.contains(q.below());
            up.add(q);
            h.runAfterDelay(when, () -> {
                p.setShiftKeyDown(false);
                h.assertTrue(click(h, p, item, 1, q.below(), Direction.UP, heads(cap).getOpposite().toYRot()), b.get("id") + " refused on " + name);
            });
            if (!stacked) h.runAfterDelay(when + 3, () -> {
                p.setShiftKeyDown(true);
                for (int k = 0; k < cap % 90 / 5; k++) h.assertTrue(click(h, p, pacraft("wrench"), 1, q, Direction.UP, 0), "the wrench does not turn " + b.get("id"));
                p.setShiftKeyDown(false);
            });
            when += 6;
        }
        h.runAfterDelay(when + 20, () -> {
            for (int i = 0; i < up.size(); i++) {
                BlockPos q = up.get(i);
                var b = mine.get(i);
                BlockState s = h.getBlockState(q);
                String id = b.get("id").getAsString() + " (" + b.get("modele").getAsString() + ") on " + name;
                h.assertTrue(BuiltInRegistries.BLOCK.getKey(s.getBlock()).toString().equals(b.get("modele").getAsString()), id + " fell: " + s);
                h.assertTrue(heading(h, q) == num(b, "orientation_deg"), id + " heads " + heading(h, q) + ", the plan says " + num(b, "orientation_deg"));
                VoxelShape shape = s.getShape(h.getLevel(), h.absolutePos(q));
                for (BlockPos t : BlockPos.betweenClosed(q.offset(-3, -4, -3), q.offset(3, 5, 3))) {
                    BlockState x = h.getBlockState(t);
                    if (!x.isAir() && !box(x)) h.assertTrue(!Shapes.joinIsNotEmpty(shape, x.getShape(h.getLevel(), h.absolutePos(t)).move(t.getX() - q.getX(), t.getY() - q.getY(), t.getZ() - q.getZ()), BooleanOp.AND), id + " cuts " + x + " at " + t.subtract(q));
                }
                System.out.println("[PLAN] " + name + " : " + b.get("id").getAsString() + " " + b.get("modele").getAsString() + " tient en " + num(b, "x") + " " + num(b, "y") + " " + num(b, "z") + ", cap " + heading(h, q));
            }
            for (int i = up.size() - 1; i >= 0; i--) h.assertTrue(p.gameMode.destroyBlock(h.absolutePos(up.get(i))) && h.getBlockState(up.get(i)).isAir() && count(h) == cells, mine.get(i).get("id") + " does not come off cleanly");
            spot(h, p, spots, boxes, n + 1);
        });
    }

    /** The two monitors of the booth, as the plan turns them: 10 degrees either way of their stand. */
    @GameTest(template = "grande", batch = "enceintes", timeoutTicks = 200) public static void monitorsTurnedToTheDj(GameTestHelper h) {
        if (!ModList.get().isLoaded("pacraft")) {
            System.out.println("[F1] PAcraft absent : essai avec les enceintes NON FAIT");
            h.succeed();
            return;
        }
        monitor(h, player(h), 0);
    }

    private static void monitor(GameTestHelper h, FakePlayer p, int turn) {
        empty(h);
        if (turn == 2) {
            h.succeed();
            return;
        }
        Direction front = turn == 0 ? Direction.SOUTH : Direction.NORTH;
        int want = turn == 0 ? 170 : 10;
        BlockPos q = put(h, p, "support_f1_dj", front).above();
        int cells = count(h);
        h.assertTrue(click(h, p, pacraft("res2"), 1, q.below(), Direction.UP, front.getOpposite().toYRot()), "res2 refused");
        h.runAfterDelay(4, () -> {
            p.setShiftKeyDown(true);
            for (int k = 0; k < (turn == 0 ? 70 : 2); k++) click(h, p, pacraft("wrench"), 1, q, Direction.UP, 0);
            p.setShiftKeyDown(false);
        });
        h.runAfterDelay(24, () -> {
            BlockState s = h.getBlockState(q);
            h.assertTrue(BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath().equals("res2") && heading(h, q) == want, "monitor " + s + " heads " + heading(h, q) + " instead of " + want);
            VoxelShape shape = s.getShape(h.getLevel(), h.absolutePos(q));
            for (BlockPos r : BlockPos.betweenClosed(q.offset(-2, -2, -2), q.offset(2, 2, 2))) {
                BlockState t = h.getBlockState(r);
                if (t.getBlock() instanceof PartBlock) h.assertTrue(!Shapes.joinIsNotEmpty(shape, t.getShape(h.getLevel(), h.absolutePos(r)).move(r.getX() - q.getX(), r.getY() - q.getY(), r.getZ() - q.getZ()), BooleanOp.AND), "the turned monitor cuts its stand");
            }
            System.out.println("[F1] support_f1_dj " + front + " : res2 tient, cap " + heading(h, q) + ", forme " + shape.bounds());
            h.assertTrue(p.gameMode.destroyBlock(h.absolutePos(q)) && h.getBlockState(q).isAir() && count(h) == cells, "the monitor does not come off cleanly");
            monitor(h, p, turn + 1);
        });
    }

    /** Under the DJ booth: a bay 9 wide, 2 high, 3 deep, solid floor, open to the east. Two f221 four blocks apart, clear of the walls and of each other. */
    @GameTest(template = "grande", batch = "enceintes", timeoutTicks = 100) public static void subsUnderTheBooth(GameTestHelper h) {
        if (!ModList.get().isLoaded("pacraft")) {
            System.out.println("[F1] PAcraft absent : essai avec les enceintes NON FAIT");
            h.succeed();
            return;
        }
        FakePlayer p = player(h);
        empty(h);
        int y = AT.getY();
        for (BlockPos r : BlockPos.betweenClosed(4, y, 2, 7, y + 2, 12)) h.setBlock(r, Blocks.STONE_BRICKS);
        for (BlockPos r : BlockPos.betweenClosed(5, y, 3, 7, y + 1, 11)) h.setBlock(r, Blocks.AIR);
        BlockPos[] at = {new BlockPos(6, y, 5), new BlockPos(6, y, 9)};
        for (BlockPos q : at) h.assertTrue(click(h, p, pacraft("f221"), 1, q.below(), Direction.UP, Direction.WEST.toYRot()), "f221 refused under the booth");
        h.runAfterDelay(20, () -> {
            for (BlockPos q : at) {
                BlockState s = h.getBlockState(q);
                h.assertTrue(BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath().equals("f221"), "f221 fell under the booth: " + s);
                h.assertTrue(heading(h, q) == 90, "f221 heads " + heading(h, q) + " under the booth");
                AABB b = s.getShape(h.getLevel(), h.absolutePos(q)).bounds().move(q);
                System.out.println("[F1] baie sous la cabine : f221 tient en " + q.toShortString() + ", cap 90, x " + b.minX + " a " + b.maxX + ", y " + b.minY + " a " + b.maxY + ", z " + b.minZ + " a " + b.maxZ);
                h.assertTrue(b.minX >= 5 && b.maxX <= 8 && b.minZ >= 3 && b.maxZ <= 12 && b.maxY <= y + 2 && (q == at[0] ? b.maxZ <= 7.5 : b.minZ >= 7.5), "f221 cuts the bay " + b);
            }
            for (BlockPos q : at) h.assertTrue(p.gameMode.destroyBlock(h.absolutePos(q)) && h.getBlockState(q).isAir(), "f221 cannot be taken back");
            empty(h);
            h.succeed();
        });
    }

    @GameTest(template = "grande", batch = "enceintes", timeoutTicks = 600) public static void loudspeakersNorth(GameTestHelper h) { loudspeakers(h, Direction.NORTH); }
    @GameTest(template = "grande", batch = "enceintes", timeoutTicks = 600) public static void loudspeakersEast(GameTestHelper h) { loudspeakers(h, Direction.EAST); }
    @GameTest(template = "grande", batch = "enceintes", timeoutTicks = 600) public static void loudspeakersSouth(GameTestHelper h) { loudspeakers(h, Direction.SOUTH); }
    @GameTest(template = "grande", batch = "enceintes", timeoutTicks = 600) public static void loudspeakersWest(GameTestHelper h) { loudspeakers(h, Direction.WEST); }
}
