// MB-2090 gate-level netlist
module dut (a, b, c, d, y0, y1);
  input a, b, c, d;
  output y0, y1;
  wire n1, n2, n3, n4, n5, n6;
  xor g1 (n1, b, d);
  xor g2 (n2, n1, a);
  not g3 (n3, n2);
  nand g4 (n4, n3, c);
  nand g5 (n5, n4, a);
  not g6 (n6, n5);
  and g7 (y0, n6, n4);
  and g8 (y1, n3, n6);
endmodule
