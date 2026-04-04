param(
    [string]$ProjectName,
    [string]$RootPath,
    [string]$TopEntity,
    [string]$Language = 'verilog'
)

$projectRoot = Join-Path $RootPath $ProjectName
$src = Join-Path $projectRoot 'src'
$constraints = Join-Path $projectRoot 'constraints'
$output = Join-Path $projectRoot 'output'

New-Item -ItemType Directory -Force -Path $src, $constraints, $output | Out-Null

if ($Language -eq 'verilog') {
    $file = Join-Path $src ($TopEntity + '.v')
    @"
module $TopEntity(
    input wire clk,
    input wire rst,
    output reg led
);

always @(posedge clk or posedge rst) begin
    if (rst) begin
        led <= 1'b0;
    end else begin
        led <= ~led;
    end
end

endmodule
"@ | Set-Content -Path $file
} else {
    $file = Join-Path $src ($TopEntity + '.vhd')
    @"
library ieee;
use ieee.std_logic_1164.all;

entity $TopEntity is
    port (
        clk : in std_logic;
        rst : in std_logic;
        led : out std_logic
    );
end entity;

architecture rtl of $TopEntity is
    signal led_reg : std_logic := '0';
begin
    process(clk, rst)
    begin
        if rst = '1' then
            led_reg <= '0';
        elsif rising_edge(clk) then
            led_reg <= not led_reg;
        end if;
    end process;

    led <= led_reg;
end architecture;
"@ | Set-Content -Path $file
}

Write-Output $projectRoot
