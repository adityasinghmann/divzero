import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int shortestPath(int[][] grid) {
        //@ start
        int n = grid.length;
        if (grid[0][0] == 1) return -1;
        int[][] visited = new int[n][n];
        visited[0][0] = 1;
        Queue<int[]> waiting = new ArrayDeque<>();
        waiting.add(new int[] {0, 0});
        //@ take
        while (!waiting.isEmpty()) {
            int[] cell = waiting.remove();
            int r = cell[0], c = cell[1];
            //@ goal
            if (r == n - 1 && c == n - 1) return visited[r][c];
            //@ spread
            for (int y = Math.max(r - 1, 0); y <= Math.min(r + 1, n - 1); y++) {
                for (int x = Math.max(c - 1, 0); x <= Math.min(c + 1, n - 1); x++) {
                    if (grid[y][x] == 1 || visited[y][x] != 0) continue;
                    visited[y][x] = visited[r][c] + 1;
                    waiting.add(new int[] {y, x});
                }
            }
        //@ -
        }
        //@ none
        return -1;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] grid = new int[rows][cols];
        for (int[] row : grid) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        System.out.println(shortestPath(grid));
    //@ -
    }
}
