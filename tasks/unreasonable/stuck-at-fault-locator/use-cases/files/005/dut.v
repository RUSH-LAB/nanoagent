// mul2x2: structural netlist
module mul2x2 (a1, a0, b1, b0, p3, p2, p1, p0);
  input a1, a0, b1, b0;
  output p3, p2, p1, p0;
  wire m1, m2, m3, c1;
  and U1 (p0, a0, b0);
  and U2 (m1, a1, b0);
  and U3 (m2, a0, b1);
  and U4 (m3, a1, b1);
  xor U5 (p1, m1, m2);
  and U6 (c1, m1, m2);
  xor U7 (p2, m3, c1);
  and U8 (p3, m3, c1);
endmodule
