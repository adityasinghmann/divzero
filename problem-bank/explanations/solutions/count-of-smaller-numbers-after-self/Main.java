import java.io.*;
import java.util.*;

public class Main {
    static int[] smallerAfter(int[] nums) {
        //@ ranks
        int[] order = Arrays.stream(nums).sorted().distinct().toArray();
        //@ start
        int n = nums.length, size = order.length;
        int[] tree = new int[size + 1], out = new int[n];
        for (int i = n - 1; i >= 0; i--) {
            int rank = Arrays.binarySearch(order, nums[i]);
            //@ count
            for (int k = rank; k > 0; k -= k & -k) out[i] += tree[k];
            //@ add
            for (int k = rank + 1; k <= size; k += k & -k) tree[k]++;
        //@ -
        }
        //@ done
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        StringBuilder out = new StringBuilder();
        for (int x : smallerAfter(nums)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
