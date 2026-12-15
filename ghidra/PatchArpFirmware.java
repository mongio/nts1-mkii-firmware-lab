import ghidra.app.plugin.assembler.Assembler;
import ghidra.app.plugin.assembler.Assemblers;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.lang.Register;
import ghidra.program.model.mem.Memory;
import java.io.FileOutputStream;
import java.io.PrintWriter;
import java.math.BigInteger;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.security.MessageDigest;
import java.util.HexFormat;

public class PatchArpFirmware extends GhidraScript {
 private static final long IMAGE_BASE = 0x08000000L;
 private static final int IMAGE_SIZE = 0x7fc00;
 private static final long CAVE_START = 0x08056ce0L;
 private static final long TABLE = 0x08056f00L;
 private static final long STR_UP2 = 0x08056f60L;
 private static final long STR_RIP = 0x08056f65L;
 private static final String BASE_SHA256 = "b63df176d3dc739e0e24aa66dcbe77a2edceec1d0cc4d02b3e2035dd6e9e3bbd";
 private static final String PATCHED_SHA256 = "d08f3995dc24afe62920e2d344809f532a1eb1a374218f29fb1d196f2614304d";

 private Address a(long x) { return toAddr(x); }

 private void writeBytes(long address, byte[] data) throws Exception {
  currentProgram.getMemory().setBytes(a(address), data);
 }

 private void writeLE32(long address, long value) throws Exception {
  byte[] b = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN).putInt((int)value).array();
  writeBytes(address, b);
 }

 private void assertBytes(long address, int... expected) throws Exception {
  for (int i=0; i<expected.length; i++) {
   int got = currentProgram.getMemory().getByte(a(address+i)) & 0xff;
   if (got != expected[i]) throw new RuntimeException(
    String.format("Original byte mismatch at %08X: got %02X expected %02X", address+i, got, expected[i]));
  }
 }

 private String sha256(byte[] data) throws Exception {
  return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(data));
 }

 public void run() throws Exception {
  if (getScriptArgs().length < 1) throw new RuntimeException("Usage: PatchArpFirmware.java <output.bin>");
  Memory mem = currentProgram.getMemory();
  if (mem.getBlock(a(IMAGE_BASE)) == null || mem.getBlock(a(IMAGE_BASE)).getStart().getOffset() != IMAGE_BASE)
   throw new RuntimeException("Expected flash block at 0x08000000; got " + mem.getBlock(a(IMAGE_BASE)));

  byte[] sourceImage = new byte[IMAGE_SIZE];
  mem.getBytes(a(IMAGE_BASE), sourceImage);
  if (!sha256(sourceImage).equals(BASE_SHA256)) throw new RuntimeException(
   "Unexpected source firmware SHA-256: " + sha256(sourceImage));

  // The chosen cave is an all-FF region in the supplied firmware dump.
  for (long x=CAVE_START; x<STR_RIP+5; x++) {
   if ((mem.getByte(a(x)) & 0xff) != 0xff) throw new RuntimeException(
    String.format("Code cave is not erased at %08X", x));
  }

  // Confirm the original patch points before changing them.
  assertBytes(0x0801d25eL, 0x09); // cmp r0,#9 immediate
  assertBytes(0x0801d2a4L, 0x09); // cmp r0,#9 immediate at selector entry
  assertBytes(0x0801d2e6L, 0x09); // cmp r4,#9 immediate
  assertBytes(0x0801d2eaL, 0x09); // mov.ge r4,#9 immediate
  assertBytes(0x0801ca2cL, 0x09); // cmp r1,#9 immediate
  assertBytes(0x0801ca30L, 0xdf,0xe8,0x01,0xf0); // original TBB
  assertBytes(0x0801cabaL, 0x84,0xf8,0x00,0x80); // strb.w r8,[r4,#0]
  assertBytes(0x0801d2a0L, 0xb8,0x46,0x04,0x08);
  assertBytes(0x0801d2d0L, 0xb8,0x46,0x04,0x08);

  int tx = currentProgram.startTransaction("Add UP2 and RIP arpeggiator modes");
  boolean commit = false;
  try {
   Register tmode = currentProgram.getLanguage().getRegister("TMode");
   if (tmode != null) currentProgram.getProgramContext().setValue(tmode, a(CAVE_START), a(0x08056f6aL), BigInteger.ONE);

   Assembler asm = Assemblers.getAssembler(currentProgram);

   // Extend the two UI bounds and the runtime selector range.
   asm.assemble(a(0x0801d25eL), "cmp r0,#11");
   // Preserve the original IT GE mask exactly. Only the immediates change.
   assertBytes(0x0801d2e6L, 0x09,0x2c,0xa8,0xbf,0x09,0x24);
   clearListing(a(0x0801d2e6L), a(0x0801d2ebL));
   writeBytes(0x0801d2e6L, new byte[] {11});
   writeBytes(0x0801d2eaL, new byte[] {11});
   disassemble(a(0x0801d2e6L));
   asm.assemble(a(0x0801ca2cL), "cmp r1,#11");

   // Route the existing selector, main pattern dispatch, and common arp-step update
   // through small helpers in the erased region.
   asm.assemble(a(0x0801d2a4L), "b.w 0x08056ce0");
   asm.assemble(a(0x0801ca30L), "b.w 0x08056d50");
   asm.assemble(a(0x0801cabaL), "b.w 0x08056e20");

   // Selector helper. It keeps the original descriptor format, clears the private
   // repeat phase byte on every pattern change, and preserves the original display call.
   asm.assemble(a(0x08056ce0L),
    "push {r4,r5,r6,lr}",
    "cmp r0,#12",
    "bcs 0x08056d20",
    "movw r4,#0x6f00",
    "movt r4,#0x0805",
    "movw r3,#0xf540",
    "movt r3,#0x2400",
    "add.w r5,r4,r0,lsl #3",
    "ldrb r2,[r5,#5]",
    "strb r2,[r3,#0xb]",
    "movs r2,#0",
    "strb r2,[r3,#0xc]",
    "cbz r1,0x08056d20",
    "ldrb r1,[r5,#4]",
    "movw r3,#0x03e8",
    "ldr.w r0,[r4,r0,lsl #3]",
    "movs r2,#0",
    "bl 0x0801959c",
    "pop {r4,r5,r6,pc}"
   );
   asm.assemble(a(0x08056d20L), "pop {r4,r5,r6,pc}");

   // A compact TBB keeps all registers untouched for the ten original patterns.
   asm.assemble(a(0x08056d50L), "tbb [pc,r1]");
   writeBytes(0x08056d54L, new byte[] {6,8,10,12,14,16,18,20,22,24,26,28});
   asm.assemble(a(0x08056d60L),
    "b.w 0x0801cb0c", // UP
    "b.w 0x0801cbac", // DOWN
    "b.w 0x0801cae6", // U-D (resolved by the original direction switch)
    "b.w 0x0801cae6", // D-U
    "b.w 0x0801cac4", // CONV
    "b.w 0x0801ca42", // DIV
    "b.w 0x0801cae6", // C-D
    "b.w 0x0801cae6", // D-C
    "b.w 0x0801cb7c", // RAND
    "b.w 0x0801cb26", // STOC
    "b.w 0x08056d90", // UP2
    "b.w 0x0801cb0c"  // RIP uses the ascending note calculation
   );
   asm.assemble(a(0x08056d90L),
    "add.w r11,r11,r11",
    "udiv r0,r11,r9",
    "mls r11,r9,r0,r11",
    "b.w 0x0801cb0c"
   );

   // After an emitted note, alternate hold/advance for RIP. The first hit preserves
   // the current position; the second accepts the normal next position.
   asm.assemble(a(0x08056e20L),
    "strb.w r8,[r4,#0]",
    "ldr r0,[sp,#8]",
    "cmp r0,#11",
    "bne 0x08056e3a",
    "ldrb r0,[r4,#0xc]",
    "movs r1,#1",
    "eors r0,r1",
    "strb r0,[r4,#0xc]",
    "cmp r0,#1",
    "bne 0x08056e3a",
    "mov r0,r11",
    "strb r0,[r4,#0]",
    "b.w 0x0801cabe"
   );
   // Both short branches must land at the first halfword of the return.
   assertBytes(0x08056e28L, 0x07,0xd1);
   assertBytes(0x08056e34L, 0x01,0xd1);
   assertBytes(0x08056e3aL, 0xc5,0xf7,0x40,0xbe);

   // New twelve-entry descriptor list. The original ten names remain in their
   // original string storage; only UP2/RIP strings are added to the erased region.
   ByteBuffer descriptors = ByteBuffer.allocate(12*8).order(ByteOrder.LITTLE_ENDIAN);
   long[] labels = {0x0804461bL,0x08044620L,0x08044625L,0x0804462aL,0x0804462fL,
                    0x08044634L,0x08044639L,0x0804463eL,0x08044643L,0x08044648L,
                    STR_UP2,STR_RIP};
   for (int i=0; i<12; i++) {
    descriptors.putInt((int)labels[i]);
    descriptors.put((byte)4);
    descriptors.put((byte)i);
    descriptors.put((byte)0);
    descriptors.put((byte)0);
   }
   writeBytes(TABLE, descriptors.array());
   writeBytes(STR_UP2, new byte[] {0x55,0x50,0x32,0x20,0}); // "UP2 "
   writeBytes(STR_RIP, new byte[] {0x52,0x49,0x50,0x20,0}); // "RIP "

   // Both label builders use this table pointer.
   writeLE32(0x0801d2a0L, TABLE);
   writeLE32(0x0801d2d0L, TABLE);

   // This halfword is data after the unconditional return. Keep the
   // little-endian 16-bit sum of the payload equal to the original.
   byte[] modified = new byte[IMAGE_SIZE];
   if (mem.getBytes(a(IMAGE_BASE), modified) != IMAGE_SIZE)
    throw new IllegalStateException("Incomplete image");
   ByteBuffer oldWords = ByteBuffer.wrap(sourceImage).order(ByteOrder.LITTLE_ENDIAN);
   ByteBuffer newWords = ByteBuffer.wrap(modified).order(ByteOrder.LITTLE_ENDIAN);
   int balance = newWords.getShort(0x56e3e);
   while (oldWords.hasRemaining()) balance = (balance + oldWords.getShort() - newWords.getShort()) & 0xffff;
   writeBytes(0x08056e3eL, new byte[] {(byte)balance, (byte)(balance >>> 8)});

   // Export the exact flash image size expected by the VSB payload.
   byte[] image = new byte[IMAGE_SIZE];
   mem.getBytes(a(IMAGE_BASE), image);
   if (!sha256(image).equals(PATCHED_SHA256)) throw new RuntimeException(
    "Unexpected patched image SHA-256: " + sha256(image));
   try (FileOutputStream out = new FileOutputStream(getScriptArgs()[0])) {
    out.write(image);
   }
   commit = true;
  }
  finally { currentProgram.endTransaction(tx, commit); }
  println("Patched image written to " + getScriptArgs()[0]);
 }
}
