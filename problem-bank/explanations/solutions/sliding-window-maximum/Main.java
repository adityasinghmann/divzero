import java.io.*;
import java.util.*;

public class Main {
    static List<Integer> maxima(int[] nums, int k) {
        //@ start
        Deque<Integer> line = new ArrayDeque<>();
        List<Integer> out = new ArrayList<>();
        for (int i = 0; i < nums.length; i++) {
            //@ expire
            if (!line.isEmpty() && line.peekFirst() == i - k) line.pollFirst();
            while (!line.isEmpty() && nums[line.peekLast()] <= nums[i]) {
                //@ weaker
                line.pollLast();
            //@ -
            }
            //@ join
            line.addLast(i);
            //@ report
            if (i >= k - 1) out.add(nums[line.peekFirst()]);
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
        int k = Integer.parseInt(in.readLine().trim());
        StringBuilder out = new StringBuilder();
        for (int x : maxima(nums, k)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
