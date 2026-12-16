// add2: structural netlist
module add2 (a1, a0, b1, b0, s1, s0, c2);
  input a1, a0, b1, b0;
  output s1, s0, c2;
  wire c1, p1, g1, t1;
  xor U1 (s0, a0, b0);
  and U2 (c1, a0, b0);
  xor U3 (p1, a1, b1);
  xor U4 (s1, p1, c1);
  and U5 (g1, a1, b1);
  and U6 (t1, p1, c1);
  or U7 (c2, g1, t1);
endmodule
