import java.io.*;
import java.util.*;

public class Main {
    static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    static int countIslands(char[][] grid) {
        //@ start
        int rows = grid.length, cols = grid[0].length, count = 0;
        int[][] island = new int[rows][cols];
        Queue<int[]> waiting = new ArrayDeque<>();
        //@ scan
        for (int i = 0; i < rows * cols; i++) {
            int r0 = i / cols, c0 = i % cols;
            if (grid[r0][c0] == '0' || island[r0][c0] != 0) continue;
            //@ new
            count++;
            island[r0][c0] = count;
            waiting.add(new int[] {r0, c0});
            //@ take
            while (!waiting.isEmpty()) {
                int[] cell = waiting.remove();
                //@ spread
                for (int[] step : STEPS) {
                    int y = cell[0] + step[0], x = cell[1] + step[1];
                    if (y < 0 || x < 0 || y == rows || x == cols) continue;
                    if (grid[y][x] == '0' || island[y][x] != 0) continue;
                    island[y][x] = count;
                    waiting.add(new int[] {y, x});
                }
            //@ -
            }
        }
        //@ done
        return count;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int rows = Integer.parseInt(in.readLine().trim().split(" ")[0]);
        char[][] grid = new char[rows][];
        for (int r = 0; r < rows; r++) grid[r] = in.readLine().trim().toCharArray();
        System.out.println(countIslands(grid));
    //@ -
    }
}
