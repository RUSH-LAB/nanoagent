// QX-4418 gate-level netlist
module dut (a, b, c, d, y0, y1);
  input a, b, c, d;
  output y0, y1;
  wire n1, n2, n3, n4, n5, n6;
  or g1 (n1, b, a);
  or g2 (n2, d, c);
  not g3 (n3, n2);
  xor g4 (n4, n1, a);
  not g5 (n5, n3);
  and g6 (n6, n5, b);
  or g7 (y0, n6, a);
  nor g8 (y1, n4, n6);
endmodule
