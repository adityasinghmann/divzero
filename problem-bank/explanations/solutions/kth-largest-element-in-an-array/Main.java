import java.io.*;
import java.util.*;

public class Main {
    static int kthLargest(int[] nums, int k) {
        //@ start
        PriorityQueue<Integer> heap = new PriorityQueue<>();
        for (int x : nums) {
            //@ add
            heap.add(x);
            //@ drop
            if (heap.size() > k) heap.poll();
        //@ -
        }
        //@ done
        return heap.peek();
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] nums = new int[n];
        for (int i = 0; i < n; i++) nums[i] = Integer.parseInt(tokens.nextToken());
        int k = Integer.parseInt(in.readLine().trim());
        System.out.println(kthLargest(nums, k));
    //@ -
    }
}
