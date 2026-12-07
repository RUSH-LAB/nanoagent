// LT-0533 gate-level netlist
module dut (a, b, c, d, y0, y1);
  input a, b, c, d;
  output y0, y1;
  wire n1, n2, n3, n4, n5, n6;
  nor g1 (n1, d, a);
  xor g2 (n2, c, a);
  nand g3 (n3, n2, b);
  nand g4 (n4, n3, n1);
  or g5 (n5, n4, a);
  not g6 (n6, n5);
  nand g7 (y0, n6, n5);
  nand g8 (y1, n4, b);
endmodule
