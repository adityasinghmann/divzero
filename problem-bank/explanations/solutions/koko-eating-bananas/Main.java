import java.io.*;
import java.util.*;

public class Main {
    static long hoursAt(int[] piles, int speed) {
        //@ hours
        long total = 0;
        for (int pile : piles) total += (pile + speed - 1L) / speed;
        return total;
    //@ -
    }

    static int slowest(int[] piles, int h) {
        //@ start
        int lo = 1, hi = Arrays.stream(piles).max().getAsInt();
        while (lo < hi) {
            //@ middle
            int mid = lo + (hi - lo) / 2;
            long needed = hoursAt(piles, mid);
            //@ cut
            if (needed <= h) hi = mid;
            else lo = mid + 1;
        //@ -
        }
        //@ done
        return lo;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] piles = new int[n];
        for (int i = 0; i < n; i++) piles[i] = Integer.parseInt(tokens.nextToken());
        int h = Integer.parseInt(in.readLine().trim());
        System.out.println(slowest(piles, h));
    //@ -
    }
}
