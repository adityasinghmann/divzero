import java.io.*;
import java.util.*;

public class Main {
    static int[] nextGreater(int[] nums) {
        //@ start
        int n = nums.length;
        int[] answer = new int[n];
        Arrays.fill(answer, -1);
        Deque<Integer> stack = new ArrayDeque<>();
        for (int step = 0; step < 2 * n; step++) {
            int i = step % n;
            while (!stack.isEmpty() && nums[stack.peek()] < nums[i]) {
                //@ larger
                answer[stack.pop()] = nums[i];
            //@ -
            }
            //@ push
            if (step < n) stack.push(i);
        //@ -
        }
        //@ done
        return answer;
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
        for (int x : nextGreater(nums)) out.append(x).append(" ");
        System.out.println(out);
    //@ -
    }
}
