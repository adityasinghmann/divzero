import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    static int fewestRemovals(int[][] grid) {
        //@ start
        final int FAR = 1000000000;
        int rows = grid.length, cols = grid[0].length;
        int[][] removed = new int[rows][cols];
        for (int[] row : removed) Arrays.fill(row, FAR);
        removed[0][0] = 0;
        Deque<int[]> line = new ArrayDeque<>();
        line.add(new int[] {0, 0});
        //@ take
        while (!line.isEmpty()) {
            int[] cell = line.removeFirst();
            int r = cell[0], c = cell[1];
            //@ spread
            for (int[] step : STEPS) {
                int y = r + step[0], x = c + step[1];
                if (y < 0 || x < 0 || y == rows || x == cols) continue;
                int total = removed[r][c] + grid[y][x];
                if (total >= removed[y][x]) continue;
                removed[y][x] = total;
                if (grid[y][x] == 0) line.addFirst(new int[] {y, x});
                else line.addLast(new int[] {y, x});
            }
        //@ -
        }
        //@ done
        return removed[rows - 1][cols - 1];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] grid = new int[rows][cols];
        for (int[] row : grid) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        System.out.println(fewestRemovals(grid));
    //@ -
    }
}
