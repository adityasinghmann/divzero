import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static boolean contains(int[][] matrix, int target) {
        //@ start
        int rows = matrix.length, cols = matrix[0].length;
        int lo = 0, hi = rows * cols - 1;
        while (lo <= hi) {
            //@ middle
            int mid = (lo + hi) / 2;
            int value = matrix[mid / cols][mid % cols];
            if (value == target) return true;
            //@ cut
            if (value < target) lo = mid + 1;
            else hi = mid - 1;
        //@ -
        }
        //@ done
        return false;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] matrix = new int[rows][cols];
        for (int[] row : matrix) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        System.out.println(contains(matrix, next()));
    //@ -
    }
}
