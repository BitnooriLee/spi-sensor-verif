module traffic_fsm(input clk, input rst, input tick, output reg [1:0] state);
localparam RED = 2'd0, GREEN = 2'd1, YELLOW = 2'd2;
always @(posedge clk) begin
    if (rst)
        state <= RED;
    else if (tick)
        case (state)
            RED:    state <= GREEN;
            GREEN:  state <= YELLOW;
            YELLOW: state <= RED;
            default: state <= RED;
        endcase
end
endmodule


