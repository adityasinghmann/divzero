import java.io.*;
import java.util.*;

public class Main {
    static int place(int n, int row, boolean[] columns, boolean[] falling,
                     boolean[] rising) {
        //@ full
        if (row == n) return 1;
        int ways = 0;
        for (int c = 0; c < n; c++) {
            //@ free
            if (columns[c] || falling[row - c + n] || rising[row + c]) continue;
            //@ choose
            columns[c] = falling[row - c + n] = rising[row + c] = true;
            //@ deeper
            ways += place(n, row + 1, columns, falling, rising);
            //@ undo
            columns[c] = falling[row - c + n] = rising[row + c] = false;
        //@ -
        }
        //@ back
        return ways;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        boolean[] columns = new boolean[n];
        boolean[] falling = new boolean[2 * n], rising = new boolean[2 * n];
        System.out.println(place(n, 0, columns, falling, rising));
    //@ -
    }
}
