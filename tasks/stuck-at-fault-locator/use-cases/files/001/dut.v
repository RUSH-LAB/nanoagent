// QX-4417 gate-level netlist
module dut (a, b, c, d, y0, y1);
  input a, b, c, d;
  output y0, y1;
  wire n1, n2, n3, n4, n5, n6;
  or g1 (n1, c, a);
  and g2 (n2, b, d);
  nor g3 (n3, n1, c);
  nor g4 (n4, n2, c);
  xor g5 (n5, n4, a);
  xor g6 (n6, n3, n2);
  nand g7 (y0, n6, n1);
  not g8 (y1, n5);
endmodule
