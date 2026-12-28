import java.io.*;
import java.util.*;

public class Main {
    static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    static void capture(char[][] board) {
        //@ border
        int rows = board.length, cols = board[0].length;
        boolean[][] safe = new boolean[rows][cols];
        Queue<int[]> waiting = new ArrayDeque<>();
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                boolean edge = r == 0 || c == 0 || r == rows - 1 || c == cols - 1;
                if (edge && board[r][c] == 'O') {
                    safe[r][c] = true;
                    waiting.add(new int[] {r, c});
                }
            }
        }
        //@ take
        while (!waiting.isEmpty()) {
            int[] cell = waiting.remove();
            //@ spread
            for (int[] step : STEPS) {
                int y = cell[0] + step[0], x = cell[1] + step[1];
                if (y < 0 || x < 0 || y == rows || x == cols) continue;
                if (board[y][x] == 'X' || safe[y][x]) continue;
                safe[y][x] = true;
                waiting.add(new int[] {y, x});
            }
        //@ -
        }
        //@ flip
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (!safe[r][c]) board[r][c] = 'X';
            }
        }
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int rows = Integer.parseInt(in.readLine().trim().split(" ")[0]);
        char[][] board = new char[rows][];
        for (int r = 0; r < rows; r++) board[r] = in.readLine().trim().toCharArray();
        capture(board);
        StringBuilder out = new StringBuilder();
        for (char[] row : board) out.append(row).append("\n");
        System.out.print(out);
    //@ -
    }
}
