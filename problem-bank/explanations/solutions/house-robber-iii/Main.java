import java.io.*;
import java.util.*;

public class Main {
    static int rob(int[] money, int[] left, int[] right) {
        //@ start
        int n = money.length;
        int[] take = new int[n + 1], leave = new int[n + 1];
        //@ loop
        for (int i = n - 1; i >= 0; i--) {
            int l = left[i], r = right[i];
            //@ take
            take[i] = money[i] + leave[l] + leave[r];
            //@ leave
            leave[i] = Math.max(take[l], leave[l]) + Math.max(take[r], leave[r]);
        //@ -
        }
        //@ done
        return Math.max(take[0], leave[0]);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int count = Integer.parseInt(in.readLine().trim());
        String[] tokens = in.readLine().trim().split(" ");
        int n = 0;
        for (String token : tokens) {
            if (!token.equals("null")) n++;
        }
        // Houses are numbered in level order. The number n stands for a missing child.
        int[] money = new int[n], left = new int[n], right = new int[n];
        Arrays.fill(left, n);
        Arrays.fill(right, n);
        int child = 0;
        for (int t = 0; t < count; t++) {
            if (tokens[t].equals("null")) continue;
            money[child] = Integer.parseInt(tokens[t]);
            if (t > 0) (t % 2 == 1 ? left : right)[(t - 1) / 2] = child;
            child++;
        }
        System.out.println(rob(money, left, right));
    //@ -
    }
}
