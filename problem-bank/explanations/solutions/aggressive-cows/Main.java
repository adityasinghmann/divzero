import java.io.*;
import java.util.*;

public class Main {
    static int cowsThatFit(int[] stalls, int gap) {
        //@ place
        int placed = 1, last = stalls[0];
        for (int stall : stalls) {
            if (stall - last >= gap) {
                placed++;
                last = stall;
            }
        }
        return placed;
    //@ -
    }

    static int widestGap(int[] stalls, int c) {
        //@ start
        Arrays.sort(stalls);
        int lo = 1, hi = stalls[stalls.length - 1] - stalls[0];
        while (lo < hi) {
            //@ middle
            int mid = lo + (hi - lo + 1) / 2;
            int placed = cowsThatFit(stalls, mid);
            //@ cut
            if (placed >= c) lo = mid;
            else hi = mid - 1;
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
        int[] stalls = new int[n];
        for (int i = 0; i < n; i++) stalls[i] = Integer.parseInt(tokens.nextToken());
        int c = Integer.parseInt(in.readLine().trim());
        System.out.println(widestGap(stalls, c));
    //@ -
    }
}
