import java.io.*;
import java.util.*;

public class Main {
    static long largestRectangle(int[] bars) {
        //@ start
        int[] heights = Arrays.copyOf(bars, bars.length + 1);
        Deque<Integer> stack = new ArrayDeque<>();
        long best = 0;
        for (int i = 0; i < heights.length; i++) {
            while (!stack.isEmpty() && heights[stack.peek()] >= heights[i]) {
                //@ close
                long height = heights[stack.pop()];
                int left = stack.isEmpty() ? 0 : stack.peek() + 1;
                best = Math.max(best, height * (i - left));
            //@ -
            }
            //@ push
            stack.push(i);
        //@ -
        }
        //@ done
        return best;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        StringTokenizer tokens = new StringTokenizer(in.readLine());
        int[] bars = new int[n];
        for (int i = 0; i < n; i++) bars[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(largestRectangle(bars));
    //@ -
    }
}
