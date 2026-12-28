import java.io.*;
import java.util.*;

public class Main {
    static int maxArea(int[] height) {
        //@ init
        int left = 0, right = height.length - 1;
        int best = 0;
        //@ loop
        while (left < right) {
            //@ area
            int area = (right - left) * Math.min(height[left], height[right]);
            best = Math.max(best, area);
            //@ move-left
            if (height[left] < height[right]) {
                left++;
            //@ move-right
            } else {
                right--;
            }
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
        int[] height = new int[n];
        for (int i = 0; i < n; i++) height[i] = Integer.parseInt(tokens.nextToken());
        System.out.println(maxArea(height));
    //@ -
    }
}
