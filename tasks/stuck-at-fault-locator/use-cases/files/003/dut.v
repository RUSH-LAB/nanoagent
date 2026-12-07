// MB-2071 gate-level netlist
module dut (a, b, c, d, y0, y1);
  input a, b, c, d;
  output y0, y1;
  wire n1, n2, n3, n4, n5, n6;
  not g1 (n1, d);
  and g2 (n2, n1, b);
  nand g3 (n3, n2, n1);
  not g4 (n4, n3);
  and g5 (n5, a, d);
  or g6 (n6, n4, n5);
  xor g7 (y0, n6, c);
  not g8 (y1, a);
endmodule
