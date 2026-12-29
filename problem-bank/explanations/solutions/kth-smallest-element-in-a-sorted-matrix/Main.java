import java.io.*;
import java.util.*;

public class Main {
    static StreamTokenizer in = new StreamTokenizer(new InputStreamReader(System.in));

    static int next() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }

    static int countUpTo(int[][] matrix, long limit) {
        //@ stairs
        int n = matrix.length, count = 0;
        int c = n - 1;
        for (int r = 0; r < n; r++) {
            while (c >= 0 && matrix[r][c] > limit) c--;
            count += c + 1;
        }
        return count;
    //@ -
    }

    static long kthSmallest(int[][] matrix, int k) {
        //@ start
        long lo = matrix[0][0], hi = matrix[matrix.length - 1][matrix.length - 1];
        while (lo < hi) {
            //@ middle
            long mid = lo + (hi - lo) / 2;
            int count = countUpTo(matrix, mid);
            //@ cut
            if (count >= k) hi = mid;
            else lo = mid + 1;
        //@ -
        }
        //@ done
        return lo;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        int rows = next(), cols = next();
        int[][] matrix = new int[rows][cols];
        for (int[] row : matrix) {
            for (int c = 0; c < cols; c++) row[c] = next();
        }
        System.out.println(kthSmallest(matrix, next()));
    //@ -
    }
}
