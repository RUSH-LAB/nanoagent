// fa_x1: structural netlist
module fa_x1 (a, b, cin, sum, cout);
  input a, b, cin;
  output sum, cout;
  wire n1, n2, n3;
  xor U1 (n1, a, b);
  xor U2 (sum, n1, cin);
  and U3 (n2, a, b);
  and U4 (n3, n1, cin);
  or U5 (cout, n2, n3);
endmodule
