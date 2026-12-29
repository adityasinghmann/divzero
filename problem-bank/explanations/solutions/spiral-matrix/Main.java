import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static List<Integer> spiral(int[][] matrix) {
        //@ start
        int top = 0, bottom = matrix.length - 1;
        int left = 0, right = matrix[0].length - 1;
        List<Integer> out = new ArrayList<>();
        while (top <= bottom && left <= right) {
            //@ east
            for (int c = left; c <= right; c++) out.add(matrix[top][c]);
            top++;
            //@ south
            for (int r = top; r <= bottom; r++) out.add(matrix[r][right]);
            right--;
            //@ stop
            if (top > bottom || left > right) break;
            //@ west
            for (int c = right; c >= left; c--) out.add(matrix[bottom][c]);
            bottom--;
            //@ north
            for (int r = bottom; r >= top; r--) out.add(matrix[r][left]);
            left++;
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] matrix = new int[rows][cols];
        for (int[] row : matrix) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        StringBuilder line = new StringBuilder();
        for (int x : spiral(matrix)) line.append(x).append(" ");
        System.out.println(line);
    //@ -
    }
}
