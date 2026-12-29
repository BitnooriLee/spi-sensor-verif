module edge_det(input clk, input rst, input sig, output reg rise);
reg prev; 
always @(posedge clk) begin
if (rst) begin
    rise <= 0;
    prev <= 0;
    end
else begin
    rise <= sig & ~prev;
    prev <= sig;
    end
end
endmodule
