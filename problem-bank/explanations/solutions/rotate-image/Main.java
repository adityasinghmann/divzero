import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static void rotate(int[][] matrix) {
        //@ flip
        int n = matrix.length;
        for (int r = 0; r < n; r++) {
            for (int c = r + 1; c < n; c++) {
                int value = matrix[r][c];
                matrix[r][c] = matrix[c][r];
                matrix[c][r] = value;
            }
        }
        //@ turn
        for (int[] row : matrix) {
            for (int c = 0; c < n / 2; c++) {
                int value = row[c];
                row[c] = row[n - 1 - c];
                row[n - 1 - c] = value;
            }
        }
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] matrix = new int[rows][cols];
        for (int[] row : matrix) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        rotate(matrix);
        StringBuilder out = new StringBuilder();
        for (int[] row : matrix) {
            StringJoiner line = new StringJoiner(" ", "", "\n");
            for (int value : row) line.add(String.valueOf(value));
            out.append(line);
        }
        System.out.print(out);
    //@ -
    }
}
