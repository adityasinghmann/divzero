import java.io.*;
import java.util.*;

public class Main {
    static long[] best, extra;

    static void build(int[] nums, int node, int low, int high) {
        //@ leaf
        if (low == high) {
            best[node] = nums[low];
            return;
        }
        //@ build
        int mid = (low + high) / 2;
        build(nums, 2 * node, low, mid);
        build(nums, 2 * node + 1, mid + 1, high);
        best[node] = Math.max(best[2 * node], best[2 * node + 1]);
    //@ -
    }

    static void add(int node, int low, int high, int l, int r, int v) {
        //@ cover
        if (l <= low && high <= r) {
            best[node] += v;
            extra[node] += v;
            return;
        }
        //@ parts
        int mid = (low + high) / 2;
        if (l <= mid) add(2 * node, low, mid, l, r, v);
        if (r > mid) add(2 * node + 1, mid + 1, high, l, r, v);
        //@ again
        best[node] = Math.max(best[2 * node], best[2 * node + 1]) + extra[node];
    //@ -
    }

    static long largest(int node, int low, int high, int l, int r) {
        //@ whole
        if (l <= low && high <= r) return best[node];
        //@ ask
        int mid = (low + high) / 2;
        long out = Long.MIN_VALUE;
        if (l <= mid) out = largest(2 * node, low, mid, l, r);
        if (r > mid) out = Math.max(out, largest(2 * node + 1, mid + 1, high, l, r));
        //@ plus
        return out + extra[node];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        int count = Integer.parseInt(in.readLine().trim());
        best = new long[4 * n];
        extra = new long[4 * n];
        build(nums, 1, 0, n - 1);
        StringBuilder out = new StringBuilder();
        while (count-- > 0) {
            String[] op = in.readLine().trim().split(" ");
            int l = Integer.parseInt(op[1]), r = Integer.parseInt(op[2]);
            if (op[0].equals("add")) add(1, 0, n - 1, l, r, Integer.parseInt(op[3]));
            else out.append(largest(1, 0, n - 1, l, r)).append("\n");
        }
        System.out.print(out);
    //@ -
    }
}
