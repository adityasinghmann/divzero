import java.io.*;
import java.util.*;

public class Main {
    static int rob(int[] money) {
        //@ start
        int n = money.length;
        int[] best = new int[n + 1];
        best[0] = 0;
        best[1] = money[0];
        //@ loop
        for (int i = 2; i <= n; i++) {
            //@ choose
            int skip = best[i - 1];
            int take = best[i - 2] + money[i - 1];
            best[i] = Math.max(skip, take);
        //@ -
        }
        //@ done
        return best[n];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] money = new int[n];
        for (int i = 0; i < n; i++) money[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(rob(money));
    //@ -
    }
}
