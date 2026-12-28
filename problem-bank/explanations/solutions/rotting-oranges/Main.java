import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static final int[][] STEPS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    static int minutesToRot(int[][] grid) {
        //@ start
        int rows = grid.length, cols = grid[0].length, fresh = 0, minutes = 0;
        List<int[]> wave = new ArrayList<>();
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 2) wave.add(new int[] {r, c});
                if (grid[r][c] == 1) fresh++;
            }
        }
        //@ minute
        while (fresh > 0 && !wave.isEmpty()) {
            minutes++;
            List<int[]> next = new ArrayList<>();
            //@ spread
            for (int[] cell : wave) {
                for (int[] step : STEPS) {
                    int y = cell[0] + step[0], x = cell[1] + step[1];
                    if (y < 0 || x < 0 || y == rows || x == cols) continue;
                    if (grid[y][x] != 1) continue;
                    grid[y][x] = 2;
                    fresh--;
                    next.add(new int[] {y, x});
                }
            }
            //@ next
            wave = next;
        //@ -
        }
        //@ done
        return fresh == 0 ? minutes : -1;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] grid = new int[rows][cols];
        for (int[] row : grid) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        System.out.println(minutesToRot(grid));
    //@ -
    }
}
